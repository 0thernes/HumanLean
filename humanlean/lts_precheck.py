"""Pre-PR checker for Left to Solve submissions.

Usage: python3 -m humanlean lts-precheck <file.lean> <problem-id> [--lts-repo PATH] [--json]

Checks (PASS / FAIL / SKIP). Exit 1 if any check FAILs.

1. Statement fidelity against the official Lean statement on LTS main.
2. Banned tokens, ignoring comments and string literals.
3. #print axioms of the solution theorem (whitelist only).
4. LTS tools/check.sh, only when a usable clone is available.
5. Open PRs and Review issues that mention the problem id.

This module never claims a result is proved. A PASS on the kernel and axiom
checks means the file compiled and the printed axioms stayed inside the
whitelist, not that the mathematical problem is solved.
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from .util import PERMITTED

LTS_OWNER = "lefttosolve2"
LTS_REPO_NAME = "open-math-agents"
LTS_SLUG = f"{LTS_OWNER}/{LTS_REPO_NAME}"
LTS_LEAN = "leanprover/lean4:v4.33.1"
FC_COMMIT = "9097e2f90e66d2f6244209cb1c07f7120d17ec53"
FC_COMMIT_SHORT = "9097e2f9"
STEP_RE = re.compile(r"^(.+)\.R(\d{1,2})\.H([1-4])$")
SOLUTION_NAMES = ("OMA.solution", "OMA.disproof")

SEARCH_ROOTS = (Path("/workspace"), Path("/tmp"))
KNOWN_LTS = (
    Path("/workspace/lts/repos/oma"),
    Path("/tmp/oma_rev"),
)
KNOWN_FC = (
    Path("/workspace/lts/typecheck/fc"),
)
WALK_SKIP = {
    ".git",
    ".lake",
    ".cache",
    "__pycache__",
    "node_modules",
    "proofs",
    "statements",
    "reductions",
    "FormalConjectures",
    "FormalConjecturesForMathlib",
    "FormalConjecturesTest",
    "FormalConjecturesUtil",
    "build",
    "out",
    "dist",
    "target",
    "coverage",
}

BANNED_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("sorry", re.compile(r"\bsorry\b")),
    ("admit", re.compile(r"\badmit\b")),
    ("native_decide", re.compile(r"\bnative_decide\b")),
    ("axiom", re.compile(r"(?<![#\w.])axiom\s+\S")),
    ("unsafe", re.compile(r"\bunsafe\b")),
    ("implemented_by", re.compile(r"@\[(?:[^\]]*,\s*)?implemented_by\b|\bimplemented_by\b")),
    ("debug.skipKernelTC", re.compile(r"set_option\s+debug\.skipKernelTC\b")),
    ("autoImplicit", re.compile(r"set_option\s+(?:relaxedAutoImplicit|autoImplicit)\s+(?!false\b)\S+")),
)

AXIOM_RE = re.compile(
    r"'([^']+)'\s*(depends on axioms:\s*\[([^\]]*)\]|does not depend on any axioms)"
)


# ---------------------------------------------------------------------------
# Lean text
# ---------------------------------------------------------------------------

def strip_lean_comments(src: str) -> str:
    """Strip comments, keep string literals and «…» identifiers (LTS lint rules)."""
    res: list[str] = []
    i, n, depth = 0, len(src), 0
    while i < n:
        if depth == 0 and src[i] == "\u00ab":
            j = src.find("\u00bb", i + 1)
            if j < 0:
                res.append(src[i:])
                break
            res.append(src[i : j + 1])
            i = j + 1
            continue
        if depth == 0 and src[i] == '"':
            j = i + 1
            while j < n and src[j] != '"':
                j += 2 if src[j] == "\\" else 1
            res.append(src[i : min(j + 1, n)])
            i = n if j >= n else j + 1
            continue
        if depth == 0 and src.startswith("--", i):
            j = src.find("\n", i)
            if j < 0:
                break
            res.append("\n")
            i = j
            continue
        if src.startswith("/-", i):
            depth += 1
            i += 2
            continue
        if depth and src.startswith("-/", i):
            depth -= 1
            i += 2
            continue
        if depth == 0:
            res.append(src[i])
        i += 1
    return "".join(res)


def mask_strings(src: str) -> str:
    """Replace string interiors with spaces so token scans ignore them."""
    out: list[str] = []
    i, n = 0, len(src)
    while i < n:
        if src[i] == "\u00ab":
            j = src.find("\u00bb", i + 1)
            if j < 0:
                out.append(src[i:])
                break
            out.append(src[i : j + 1])
            i = j + 1
            continue
        if src[i] == '"':
            j = i + 1
            while j < n and src[j] != '"':
                j += 2 if src[j] == "\\" else 1
            end = min(j, n - 1)
            out.append('"' + " " * max(0, end - i - 1) + ('"' if j < n else ""))
            i = n if j >= n else j + 1
            continue
        out.append(src[i])
        i += 1
    return "".join(out)


def normalize_stmt(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def san_reduction(rid: str) -> str:
    return "R_" + re.sub(r"[^A-Za-z0-9]", "_", rid)


def san_statement(pid: str) -> str:
    return "S_" + re.sub(r"[^A-Za-z0-9]", "_", pid)


def _top_split(s: str, sep: str) -> list[str]:
    out, depth, cur, i = [], 0, "", 0
    while i < len(s):
        c = s[i]
        if c in "([{⟨":
            depth += 1
        elif c in ")]}⟩":
            depth -= 1
        if depth == 0 and s.startswith(sep, i):
            out.append(cur)
            cur = ""
            i += len(sep)
            continue
        cur += c
        i += 1
    return out + [cur]


def _unwrap(s: str) -> str:
    s = s.strip()
    while (
        s.startswith("(")
        and s.endswith(")")
        and len(_top_split(s[1:-1], ")")) == 1
        and s[1:-1].count("(") == s[1:-1].count(")")
    ):
        s = s[1:-1].strip()
    return s


def trivially_true(stmt: str) -> bool:
    core = " ".join(stmt.split())
    while True:
        m = re.match(r"∀[^,]*,\s*", core)
        if not m or ("(" in m.group(0) and m.group(0).count("(") != m.group(0).count(")")):
            break
        core = core[m.end() :]
    parts = [_unwrap(p) for p in _top_split(core, "→")]
    last = parts[-1]
    if last in parts[:-1]:
        return True
    eq = _top_split(last, "=")
    return len(eq) == 2 and _unwrap(eq[0]) == _unwrap(eq[1])


def extract_hypotheses(code: str) -> dict[int, str]:
    found: dict[int, str] = {}
    for m in re.finditer(
        r"^def\s+H([1-9])\s*:\s*Prop\s*:=\s*(.*?)(?=^\s*(?:def|theorem|lemma|end|namespace|open|section|variable|@\[)\b|\Z)",
        code,
        re.S | re.M,
    ):
        found[int(m.group(1))] = m.group(2).strip()
    return found


def extract_main_type(code: str) -> str | None:
    m = re.search(r"\btheorem\s+main\s*:", code)
    if not m:
        return None
    rest = code[m.end() :]
    typ, ok = _type_before_assign(rest)
    return typ if ok else None


def _type_before_assign(rest: str) -> tuple[str, bool]:
    depth = 0
    i = 0
    while i < len(rest):
        c = rest[i]
        if c in "([{⟨⦃":
            depth += 1
        elif c in ")]}⟩⦄":
            depth -= 1
        elif depth <= 0 and rest.startswith(":=", i):
            return rest[:i].strip(), True
        i += 1
    return rest.strip(), False


def extract_solution(code: str) -> tuple[str | None, str | None]:
    """Return (theorem name, type ascription) for OMA.solution or OMA.disproof."""
    m = re.search(r"\btheorem\s+(OMA\.(?:solution|disproof))\s*:", code)
    if not m:
        return None, None
    typ, ok = _type_before_assign(code[m.end() :])
    if not ok:
        return m.group(1), None
    return m.group(1), typ


# ---------------------------------------------------------------------------
# Vacuity
# ---------------------------------------------------------------------------

_FALSE_LIT = re.compile(
    r"(?<![\w.])False(?![\w.])|(?<![\w.])(?:0\s*=\s*1|1\s*=\s*0|True\s*=\s*False|False\s*=\s*True)(?![\w.])"
)
_EMPTY_BINDER = re.compile(
    r"(?:[(（]\s*[^:()]*:|(?:∀|∃|exists)\s+[^:,()\[\]]*:)\s*"
    r"(?:Empty|PEmpty|False|Fin\s+0|Fin\s*\(\s*0\s*\))"
)
_ISEMPTY = re.compile(r"\[(?:[^[\]]*?\s)?IsEmpty\s+([^\]]+)\]")
_NONEMPTY = re.compile(r"\[(?:[^[\]]*?\s)?Nonempty\s+([^\]]+)\]")
_NONEMPTY_BINDER = re.compile(r"[(（]\s*([^:()]+)\s*:\s*([A-Za-z_][\w'*.]*)\s*[)）]")
_NAT_LT0 = re.compile(
    r"[(（[]\s*([^:()]+)\s*:\s*(?:Nat|ℕ)\s*[)）\]][\s\S]{0,200}?\b\1\s*(?:<\s*0|≤\s*-\s*1|<=\s*-\s*1)"
)


def vacuous_flags(stmt: str) -> list[str]:
    """Heuristic flags for False-implying, contradictory, or empty-domain hypotheses."""
    if not stmt:
        return []
    text = normalize_stmt(stmt)
    flags: list[str] = []
    if trivially_true(stmt):
        flags.append("trivially true statement (P → P or x = x)")
    # Implications whose hypothesis is False / 0 = 1.
    for part in _top_split(text, "→")[:-1]:
        core = _unwrap(part)
        if _FALSE_LIT.fullmatch(core) or _FALSE_LIT.fullmatch(re.sub(r"^[^:]*:\s*", "", core).strip()):
            flags.append(f"False-implying hypothesis: {core}")
    if _EMPTY_BINDER.search(stmt):
        flags.append("empty-domain binder (Empty, PEmpty, False, or Fin 0)")
    # Contradictory instance assumptions: [IsEmpty α] and [Nonempty α]
    empty_of = {normalize_stmt(m.group(1)) for m in _ISEMPTY.finditer(stmt)}
    nonempty_of = {normalize_stmt(m.group(1)) for m in _NONEMPTY.finditer(stmt)}
    both = empty_of & nonempty_of
    if both:
        flags.append("contradictory instances [IsEmpty {0}] and [Nonempty {0}]".format(next(iter(both))))
    # [IsEmpty α] together with a binder (x : α)
    for typ in empty_of:
        if re.search(r"[(（]\s*[^:()]*:\s*" + re.escape(typ) + r"\s*[)）]", stmt):
            flags.append(f"empty-domain binder for an [IsEmpty {typ}] parameter")
            break
    if _NAT_LT0.search(stmt):
        flags.append("empty domain: a natural number hypothesized to be < 0")
    # Named hypothesis `: False`
    if re.search(r"[:{]\s*False\b", stmt):
        if "False-implying hypothesis" not in " ".join(flags):
            flags.append("False-implying hypothesis: a binder or hypothesis of type False")
    return flags


# ---------------------------------------------------------------------------
# Repo discovery and official-statement fetch
# ---------------------------------------------------------------------------

def looks_like_lts(path: Path) -> bool:
    if not path.is_dir():
        return False
    if (path / "tools" / "check.sh").is_file():
        return (path / "statements").is_dir() or (path / "proofs").is_dir() or (path / "data" / "catalog.json").is_file()
    return (path / "statements").is_dir() and (path / "proofs").is_dir() and (path / "tools" / "lint.py").is_file()


def _walk_for_lts(root: Path, limit: int = 12) -> list[Path]:
    found: list[Path] = []
    if not root.is_dir():
        return found
    try:
        for dirpath, dirnames, _files in os.walk(root, followlinks=False):
            rel = Path(dirpath).relative_to(root)
            depth = 0 if rel.as_posix() == "." else len(rel.parts)
            dirnames[:] = [d for d in dirnames if d not in WALK_SKIP and not d.startswith(".")]
            if depth > 4:
                dirnames.clear()
                continue
            p = Path(dirpath)
            if looks_like_lts(p):
                found.append(p)
                if len(found) >= limit:
                    return found
    except OSError:
        return found
    return found


def discover_lts_repos(explicit: Path | None = None) -> list[Path]:
    ordered: list[Path] = []
    seen: set[Path] = set()

    def add(path: Path | None) -> None:
        if path is None:
            return
        try:
            path = path.resolve()
        except OSError:
            return
        if path in seen or not looks_like_lts(path):
            return
        seen.add(path)
        ordered.append(path)

    add(explicit)
    for path in KNOWN_LTS:
        add(path)
    for root in SEARCH_ROOTS:
        # Named clones first (cheap glob at a few depths).
        try:
            for match in root.glob("open-math-agents"):
                add(match)
            for match in root.glob("*/open-math-agents"):
                add(match)
            for match in root.glob("*/*/open-math-agents"):
                add(match)
        except OSError:
            pass
        for match in _walk_for_lts(root):
            add(match)
    return ordered


def prefer_repo(repos: list[Path]) -> Path | None:
    if not repos:
        return None

    def score(p: Path) -> tuple[int, int]:
        check = (p / "tools" / "check.sh").is_file()
        data = (p / "data" / "catalog.json").is_file()
        return (int(check) + int(data), int(check))

    return sorted(repos, key=score, reverse=True)[0]


def _git_refs(repo: Path) -> list[str]:
    refs = []
    for cand in ("origin/main", "main", "HEAD"):
        proc = subprocess.run(
            ["git", "rev-parse", "--verify", cand],
            cwd=repo,
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            refs.append(cand)
    return refs


def git_show(repo: Path, rel: str) -> str | None:
    if not (repo / ".git").exists() and not (repo / ".git").is_file():
        path = repo / rel
        if path.is_file():
            return path.read_text(errors="replace")
        return None
    for ref in _git_refs(repo):
        proc = subprocess.run(
            ["git", "show", f"{ref}:{rel}"],
            cwd=repo,
            capture_output=True,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout:
            return proc.stdout.decode("utf-8", "replace")
    path = repo / rel
    if path.is_file():
        return path.read_text(errors="replace")
    return None


def _read_json_from_repo(repo: Path, rel: str) -> dict | None:
    text = git_show(repo, rel)
    if not text:
        path = repo / rel
        if path.is_file():
            text = path.read_text(errors="replace")
    if not text:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None


def load_catalog(repos: list[Path]) -> tuple[dict, Path | None]:
    for repo in repos:
        data = _read_json_from_repo(repo, "data/catalog.json")
        if data and "problems" in data:
            return data, repo
    return {}, None


def load_extra_ids(repos: list[Path]) -> set[str]:
    ids: set[str] = set()
    for repo in repos:
        extra = _read_json_from_repo(repo, "data/extra.json")
        if extra and isinstance(extra.get("problems"), list):
            for row in extra["problems"]:
                if isinstance(row, dict) and row.get("id"):
                    ids.add(row["id"])
                elif isinstance(row, str):
                    ids.add(row)
        # Presence of a statement file on main is enough to treat the id as stated.
    return ids


def official_record(problem_id: str, repos: list[Path]) -> dict:
    """Locate the official Lean statement for problem_id on LTS main."""
    catalog, cat_repo = load_catalog(repos)
    problems = {p["id"]: p for p in catalog.get("problems", []) if isinstance(p, dict) and "id" in p}
    extra = load_extra_ids(repos)

    def first_file(rel: str) -> tuple[str | None, Path | None]:
        for repo in repos:
            text = git_show(repo, rel)
            if text is not None:
                return text, repo
        return None, None

    if problem_id in problems:
        p = problems[problem_id]
        typ = f"type_of% @{p['decl']}"
        return {
            "kind": "catalog",
            "expected_name": "OMA.solution",
            "expected_type": typ,
            "decl": p["decl"],
            "lean_preview": p.get("lean") or typ,
            "source": f"data/catalog.json ({(cat_repo or Path('?'))})",
            "module": p.get("module"),
            "import": p.get("module"),
        }

    step = STEP_RE.match(problem_id)
    if step:
        rid = f"{step.group(1)}.R{step.group(2)}"
        rel = f"reductions/{rid}.lean"
        text, repo = first_file(rel)
        typ = f"OMA.{san_reduction(rid)}.H{step.group(3)}"
        body = None
        if text is not None:
            body = extract_hypotheses(strip_lean_comments(text)).get(int(step.group(3)))
        if text is None and not repos:
            return {"kind": "missing", "error": f"no LTS clone; could not fetch {rel}"}
        if text is None:
            return {"kind": "missing", "error": f"{rel} is not on LTS main", "expected_type": typ}
        return {
            "kind": "reduction_step",
            "expected_name": "OMA.solution",
            "expected_type": typ,
            "hypothesis_body": body,
            "source": f"{rel}" + (f" ({repo})" if repo else ""),
            "import": f"OMAReductions.{san_reduction(rid)}",
        }

    rel = f"statements/{problem_id}.lean"
    text, repo = first_file(rel)
    if text is not None:
        decl = f"OMA.{san_statement(problem_id)}.main"
        main_type = extract_main_type(strip_lean_comments(text))
        return {
            "kind": "statement",
            "expected_name": "OMA.solution",
            "expected_type": f"type_of% @{decl}",
            "decl": decl,
            "main_type": main_type,
            "source": f"{rel}" + (f" ({repo})" if repo else ""),
            "import": f"OMAStatements.{san_statement(problem_id)}",
            "in_extra": problem_id in extra,
        }

    if extra and problem_id in extra:
        return {
            "kind": "missing",
            "error": f"{problem_id} is in the long-tail catalogue but statements/{problem_id}.lean is not on LTS main",
        }
    if not repos and not catalog:
        return {
            "kind": "missing",
            "error": "no LTS clone and no catalogue; cannot fetch the official statement",
        }
    return {"kind": "missing", "error": f"no official statement for {problem_id} on LTS main"}


def types_match(official: str, submitted: str) -> bool:
    return normalize_stmt(official) == normalize_stmt(submitted)


def unified_diff(official: str, submitted: str, official_name: str, submitted_name: str) -> str:
    left = [normalize_stmt(official) + "\n"]
    right = [normalize_stmt(submitted) + "\n"]
    return "".join(difflib.unified_diff(left, right, fromfile=official_name, tofile=submitted_name))


# ---------------------------------------------------------------------------
# Individual checks
# ---------------------------------------------------------------------------

def check_fidelity(source: str, problem_id: str, official: dict) -> dict:
    code = strip_lean_comments(source)
    name, typ = extract_solution(code)
    if official.get("kind") == "missing":
        return {
            "name": "statement_fidelity",
            "status": "FAIL",
            "detail": official.get("error") or "official statement not found",
            "diff": None,
            "vacuous": [],
        }
    expected_type = official["expected_type"]
    expected_name = official.get("expected_name") or "OMA.solution"
    if typ is None or name is None:
        return {
            "name": "statement_fidelity",
            "status": "FAIL",
            "detail": "no `theorem OMA.solution` or `theorem OMA.disproof` with a type ascription and `:=`",
            "diff": None,
            "vacuous": [],
        }
    if name == "OMA.disproof":
        want = f"¬ ({expected_type})"
        # Also accept ¬ expected_type without parens when expected_type is a single name.
        ok = types_match(want, typ) or types_match(f"¬ {expected_type}", typ)
        expected_display = f"theorem OMA.disproof : {want}"
    else:
        ok = types_match(expected_type, typ)
        expected_display = f"theorem {expected_name} : {expected_type}"
        if name != expected_name:
            ok = False
    submitted_display = f"theorem {name} : {typ}"
    vacuous_on = official.get("hypothesis_body") or official.get("main_type") or typ
    flags = vacuous_flags(vacuous_on)
    # Also scan the submitted type itself (expanded or otherwise).
    for extra in vacuous_flags(typ):
        if extra not in flags:
            flags.append(extra)

    if not ok:
        diff = unified_diff(expected_display, submitted_display, "lts-main", "submission")
        return {
            "name": "statement_fidelity",
            "status": "FAIL",
            "detail": "submission theorem statement does not match the official LTS statement",
            "diff": diff,
            "vacuous": flags,
            "official": expected_display,
            "submitted": submitted_display,
            "source": official.get("source"),
        }
    if flags:
        return {
            "name": "statement_fidelity",
            "status": "FAIL",
            "detail": "type text matches, but hypotheses look vacuous: " + "; ".join(flags),
            "diff": None,
            "vacuous": flags,
            "official": expected_display,
            "submitted": submitted_display,
            "source": official.get("source"),
        }
    return {
        "name": "statement_fidelity",
        "status": "PASS",
        "detail": f"matches {expected_display}" + (f" from {official.get('source')}" if official.get("source") else ""),
        "diff": None,
        "vacuous": [],
        "official": expected_display,
        "submitted": submitted_display,
        "source": official.get("source"),
    }


def check_banned(source: str) -> dict:
    code = mask_strings(strip_lean_comments(source))
    hits: list[dict] = []
    for rule, pat in BANNED_RULES:
        for m in pat.finditer(code):
            line = code.count("\n", 0, m.start()) + 1
            hits.append({"rule": rule, "line": line, "text": m.group(0).strip()[:80]})
    if hits:
        preview = "; ".join(f"L{h['line']} {h['rule']}" for h in hits[:8])
        return {
            "name": "banned_tokens",
            "status": "FAIL",
            "detail": f"{len(hits)} banned token(s): {preview}",
            "hits": hits,
        }
    return {"name": "banned_tokens", "status": "PASS", "detail": "no banned tokens", "hits": []}


def parse_axiom_report(log: str, theorem: str | None = None) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    for m in AXIOM_RE.finditer(log or ""):
        name = m.group(1)
        clause = m.group(2)
        listed = m.group(3)
        if "does not depend" in clause:
            axioms: list[str] = []
        else:
            axioms = [a.strip() for a in (listed or "").split(",") if a.strip()]
        found[name] = axioms
    if theorem:
        # Prefer the exact theorem; also accept a suffix match (root-qualified).
        for key in list(found):
            if key == theorem or key.endswith("." + theorem) or key.endswith(theorem):
                return {key: found[key]}
    return found


def axioms_illegal(axioms: list[str]) -> list[str]:
    return [a for a in axioms if a not in PERMITTED]


def check_axioms_from_log(log: str, theorem: str | None) -> dict:
    reports = parse_axiom_report(log, theorem)
    if not reports:
        return {
            "name": "axioms",
            "status": "FAIL",
            "detail": "no #print axioms line for the solution theorem was found",
            "axioms": [],
            "theorem": theorem,
        }
    # If we filtered to the theorem we get one entry; otherwise take solution-like names.
    if theorem and len(reports) == 1:
        name, axioms = next(iter(reports.items()))
    else:
        preferred = [k for k in reports if k.endswith("OMA.solution") or k.endswith("OMA.disproof") or k in SOLUTION_NAMES]
        if preferred:
            name = preferred[0]
            axioms = reports[name]
        else:
            name, axioms = next(iter(reports.items()))
    bad = axioms_illegal(axioms)
    shown = ", ".join(axioms) if axioms else "(none)"
    if bad:
        return {
            "name": "axioms",
            "status": "FAIL",
            "detail": f"{name} depends on disallowed axiom(s): {', '.join(bad)}. Allowed: {', '.join(sorted(PERMITTED))}.",
            "axioms": axioms,
            "theorem": name,
        }
    return {
        "name": "axioms",
        "status": "PASS",
        "detail": f"{name} axioms: [{shown}]",
        "axioms": axioms,
        "theorem": name,
    }


def _elan_env() -> dict[str, str]:
    env = os.environ.copy()
    elan = str(Path.home() / ".elan" / "bin")
    env["PATH"] = elan + os.pathsep + env.get("PATH", "")
    return env


def run_print_axioms(path: Path, theorem: str, timeout: int = 120) -> tuple[int, str]:
    """Compile the file and print axioms. Works only for self-contained Lean files."""
    text = path.read_text(errors="replace")
    # Avoid duplicating an existing print line.
    snippet = f"\n#print axioms {theorem}\n"
    if f"#print axioms {theorem}" not in text:
        body = text + snippet
    else:
        body = text
    with tempfile.TemporaryDirectory(prefix="hl-ax-") as tmp:
        dest = Path(tmp) / path.name
        dest.write_text(body)
        try:
            proc = subprocess.run(
                ["lean", str(dest)],
                cwd=tmp,
                env=_elan_env(),
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
        except FileNotFoundError:
            return 127, "lean is not on PATH"
        except subprocess.TimeoutExpired:
            return 124, f"lean timed out after {timeout}s"
        return proc.returncode, (proc.stdout or "") + "\n" + (proc.stderr or "")


def check_axioms(path: Path, source: str, log: str | None = None) -> dict:
    code = strip_lean_comments(source)
    name, typ = extract_solution(code)
    theorem = name or "OMA.solution"
    if log:
        return check_axioms_from_log(log, theorem)
    if typ is None and name is None:
        return {
            "name": "axioms",
            "status": "FAIL",
            "detail": "no solution theorem to audit",
            "axioms": [],
            "theorem": None,
        }
    # Files that import OMA or Mathlib or FormalConjectures need LTS check.sh, not bare lean.
    imports = re.findall(r"(?m)^\s*import\s+(\S+)", code)
    heavy = any(
        imp == "Mathlib" or imp.startswith("Mathlib.") or imp.startswith("FormalConjectures") or imp.startswith("OMA")
        for imp in imports
    )
    if heavy:
        return {
            "name": "axioms",
            "status": "SKIP",
            "detail": "file imports Mathlib, FormalConjectures, or an OMA module; axiom audit waits on LTS tools/check.sh",
            "axioms": [],
            "theorem": theorem,
        }
    code_rc, out = run_print_axioms(path, theorem)
    if code_rc == 127:
        return {"name": "axioms", "status": "SKIP", "detail": out, "axioms": [], "theorem": theorem}
    if code_rc != 0:
        tail = "\n".join(out.splitlines()[-8:])
        return {
            "name": "axioms",
            "status": "FAIL",
            "detail": f"lean exited {code_rc}; the file did not compile. {tail}",
            "axioms": [],
            "theorem": theorem,
        }
    result = check_axioms_from_log(out, theorem)
    return result


def find_formal_conjectures(lts_repo: Path | None) -> tuple[Path | None, str]:
    cands: list[Path] = []
    env = os.environ.get("OMA_FC")
    if env:
        cands.append(Path(env))
    if lts_repo:
        cands.append(lts_repo / ".oma" / "formal-conjectures")
    cands.extend(KNOWN_FC)
    for path in cands:
        if not path.is_dir():
            continue
        proc = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=path,
            capture_output=True,
            text=True,
            check=False,
        )
        sha = (proc.stdout or "").strip()
        if sha.startswith(FC_COMMIT_SHORT) or sha == FC_COMMIT:
            return path, sha
        # Accept an exact prefix even if git is missing, if a stamp file exists.
        head_file = path / ".git" / "HEAD"
        if sha and not sha.startswith(FC_COMMIT_SHORT):
            # Keep looking; record later as a fallback note.
            continue
        if not sha and (path / "FormalConjectures").is_dir():
            return path, "unknown"
    # Fallback: a checkout at the wrong commit is not used.
    wrong = []
    for path in cands:
        if path.is_dir():
            wrong.append(str(path))
    if wrong:
        return None, f"found formal-conjectures at {wrong[0]} but not at {FC_COMMIT_SHORT}"
    return None, "no formal-conjectures checkout at " + FC_COMMIT_SHORT


def run_lts_check_sh(
    path: Path,
    problem_id: str,
    lts_repo: Path | None,
    timeout: int = 600,
) -> dict:
    if lts_repo is None or not (lts_repo / "tools" / "check.sh").is_file():
        return {
            "name": "lts_check.sh",
            "status": "SKIP",
            "detail": (
                "no LTS clone with tools/check.sh was available. Pass --lts-repo PATH, "
                f"or place a clone of github.com/{LTS_SLUG} under /workspace or /tmp. "
                f"LTS uses {LTS_LEAN} plus formal-conjectures {FC_COMMIT_SHORT}. The check was not run."
            ),
            "verdict": None,
        }
    if not (lts_repo / "data" / "catalog.json").is_file():
        # lint.py requires the catalogue. Try to proceed only if we can point at one.
        has_data = False
    else:
        has_data = True
    fc, fc_note = find_formal_conjectures(lts_repo)
    # We can still run lint-only pieces via check.sh, but without FC the script faults after lint.
    work = Path(tempfile.mkdtemp(prefix="hl-lts-check-"))
    try:
        for name in ("tools", "data", "statements", "reductions", "content"):
            src = lts_repo / name
            if src.exists():
                dest = work / name
                dest.symlink_to(src)
        if not has_data:
            return {
                "name": "lts_check.sh",
                "status": "SKIP",
                "detail": (
                    f"clone {lts_repo} has tools/check.sh but no data/catalog.json, "
                    "so LTS lint cannot run. The check was not run."
                ),
                "verdict": None,
                "lts_repo": str(lts_repo),
            }
        # Place the submission where lint.py expects it.
        rel = f"proofs/{problem_id}.lean"
        dest = work / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dest)
        verdict_path = work / "verdict.json"
        env = _elan_env()
        if fc is not None:
            env["OMA_FC"] = str(fc)
        started = time.time()
        try:
            proc = subprocess.run(
                ["bash", "tools/check.sh", rel, str(verdict_path)],
                cwd=work,
                env=env,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return {
                "name": "lts_check.sh",
                "status": "FAIL",
                "detail": f"tools/check.sh timed out after {timeout}s",
                "verdict": "timeout",
                "lts_repo": str(lts_repo),
            }
        elapsed = round(time.time() - started, 2)
        payload: dict = {}
        if verdict_path.is_file():
            try:
                payload = json.loads(verdict_path.read_text())
            except json.JSONDecodeError:
                payload = {}
        verdict = payload.get("verdict") or ""
        reason = payload.get("reason") or ""
        log = payload.get("log") or ""
        if not verdict:
            if fc is None:
                return {
                    "name": "lts_check.sh",
                    "status": "SKIP",
                    "detail": (
                        f"tools/check.sh in {lts_repo} produced no verdict ({fc_note}). "
                        f"stderr tail: {(proc.stderr or '')[-400:]}. The official LTS check was not completed."
                    ),
                    "verdict": None,
                    "lts_repo": str(lts_repo),
                    "log": (proc.stderr or "")[-2000:],
                    "elapsed_s": elapsed,
                }
            return {
                "name": "lts_check.sh",
                "status": "FAIL",
                "detail": f"tools/check.sh produced no verdict (exit {proc.returncode}): {(proc.stderr or reason or '')[-400:]}",
                "verdict": None,
                "lts_repo": str(lts_repo),
                "log": ((proc.stdout or "") + "\n" + (proc.stderr or ""))[-4000:],
                "elapsed_s": elapsed,
            }
        if verdict == "accepted":
            return {
                "name": "lts_check.sh",
                "status": "PASS",
                "detail": f"tools/check.sh accepted in {elapsed}s (formal-conjectures {FC_COMMIT_SHORT}, {LTS_LEAN})",
                "verdict": verdict,
                "lts_repo": str(lts_repo),
                "log": log,
                "elapsed_s": elapsed,
            }
        if verdict == "fault":
            return {
                "name": "lts_check.sh",
                "status": "SKIP",
                "detail": f"tools/check.sh faulted (infrastructure, not a rejected proof): {reason or (proc.stderr or '')[-300:]}",
                "verdict": verdict,
                "lts_repo": str(lts_repo),
                "log": log or (proc.stderr or "")[-4000:],
                "elapsed_s": elapsed,
            }
        return {
            "name": "lts_check.sh",
            "status": "FAIL",
            "detail": f"tools/check.sh {verdict}: {reason or (proc.stderr or '')[-300:]}",
            "verdict": verdict,
            "lts_repo": str(lts_repo),
            "log": log,
            "elapsed_s": elapsed,
        }
    finally:
        shutil.rmtree(work, ignore_errors=True)


def _gh_json(args: list[str]) -> tuple[int, object, str]:
    try:
        proc = subprocess.run(
            ["gh", *args],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
    except FileNotFoundError:
        return 127, None, "gh is not on PATH"
    except subprocess.TimeoutExpired:
        return 124, None, "gh timed out"
    if proc.returncode != 0:
        return proc.returncode, None, (proc.stderr or proc.stdout or "gh failed").strip()[:400]
    try:
        return 0, json.loads(proc.stdout or "[]"), ""
    except json.JSONDecodeError:
        return 1, None, "gh returned non-JSON"


def check_dedupe(problem_id: str, gh_list=None) -> dict:
    """List open PRs and Review issues that mention the problem id, any author."""
    runner = gh_list or _gh_json
    issue_q = f'Review: {problem_id}'
    rc1, issues, err1 = runner(
        [
            "issue",
            "list",
            "-R",
            LTS_SLUG,
            "--state",
            "open",
            "--search",
            issue_q,
            "--json",
            "number,title,url,author",
            "--limit",
            "30",
        ]
    )
    rc2, prs, err2 = runner(
        [
            "pr",
            "list",
            "-R",
            LTS_SLUG,
            "--state",
            "open",
            "--search",
            problem_id,
            "--json",
            "number,title,url,author",
            "--limit",
            "30",
        ]
    )
    if rc1 == 127 or rc2 == 127:
        return {
            "name": "dedupe",
            "status": "SKIP",
            "detail": err1 or err2 or "gh is not on PATH",
            "hits": [],
        }
    if rc1 != 0 and rc2 != 0:
        return {
            "name": "dedupe",
            "status": "SKIP",
            "detail": f"gh could not list issues or PRs: {err1 or err2}",
            "hits": [],
        }
    hits: list[dict] = []
    seen: set[str] = set()

    def take(kind: str, rows: object) -> None:
        if not isinstance(rows, list):
            return
        for row in rows:
            if not isinstance(row, dict):
                continue
            title = str(row.get("title") or "")
            # Keep hits that actually mention the id or the standard Review title.
            if problem_id not in title and f"Review: {problem_id}" not in title:
                # Still keep if the search was exact enough; drop obvious noise later.
                if problem_id not in json.dumps(row):
                    continue
            number = row.get("number")
            key = f"{kind}:{number}"
            if key in seen:
                continue
            seen.add(key)
            author = row.get("author") or {}
            login = author.get("login") if isinstance(author, dict) else author
            hits.append(
                {
                    "kind": kind,
                    "number": number,
                    "title": title,
                    "url": row.get("url"),
                    "author": login,
                }
            )

    if rc1 == 0:
        take("issue", issues)
    if rc2 == 0:
        take("pr", prs)
    # Also look at open issues whose title is exactly the Review form, even if the
    # general search included extras; already filtered.
    if hits:
        preview = "; ".join(
            f"{h['kind']} #{h['number']} {h['title']}" + (f" (@{h['author']})" if h.get("author") else "")
            for h in hits[:8]
        )
        return {
            "name": "dedupe",
            "status": "FAIL",
            "detail": f"{len(hits)} open PR(s) or Review issue(s) already mention {problem_id}: {preview}",
            "hits": hits,
        }
    detail = "no open PRs or Review issues mention this id"
    if rc1 != 0:
        detail += f" (issue search failed: {err1})"
    if rc2 != 0:
        detail += f" (PR search failed: {err2})"
    status = "PASS" if rc1 == 0 or rc2 == 0 else "SKIP"
    return {"name": "dedupe", "status": status, "detail": detail, "hits": []}


# ---------------------------------------------------------------------------
# Driver
# ---------------------------------------------------------------------------

def run(
    path: Path,
    problem_id: str,
    lts_repo: Path | None = None,
    *,
    gh_list=None,
    run_check_sh: bool = True,
    axiom_log: str | None = None,
) -> dict:
    path = path.expanduser()
    if not path.is_file():
        return {
            "ok": False,
            "file": str(path),
            "problem_id": problem_id,
            "lts_repo": str(lts_repo) if lts_repo else None,
            "error": f"file not found: {path}",
            "checks": [],
        }
    source = path.read_text(errors="replace")
    if lts_repo is not None:
        # An explicit clone is the only source of official statements.
        repos = [lts_repo]
        chosen = lts_repo
    else:
        repos = discover_lts_repos()
        chosen = prefer_repo(repos)

    official = official_record(problem_id, repos)
    fidelity = check_fidelity(source, problem_id, official)
    banned = check_banned(source)
    check_sh = (
        run_lts_check_sh(path, problem_id, chosen)
        if run_check_sh
        else {
            "name": "lts_check.sh",
            "status": "SKIP",
            "detail": "not run (disabled for this invocation)",
            "verdict": None,
        }
    )
    # Prefer axioms from check.sh when it actually printed them.
    log = axiom_log or (check_sh.get("log") if check_sh.get("verdict") else None)
    axioms = check_axioms(path, source, log=log)
    # If check.sh was skipped and axioms were also skipped for heavy imports, leave both as SKIP.
    dedupe = check_dedupe(problem_id, gh_list=gh_list)

    checks = [fidelity, banned, axioms, check_sh, dedupe]
    failed = [c for c in checks if c.get("status") == "FAIL"]
    return {
        "ok": not failed,
        "file": str(path),
        "problem_id": problem_id,
        "lts_repo": str(chosen) if chosen else None,
        "toolchain": {"lean": LTS_LEAN, "formal_conjectures": FC_COMMIT},
        "checks": checks,
    }


def format_table(report: dict) -> str:
    lines = []
    if report.get("error") and not report.get("checks"):
        lines.append(report["error"])
        return "\n".join(lines) + "\n"
    lines.append(f"file:        {report.get('file')}")
    lines.append(f"problem id:  {report.get('problem_id')}")
    lines.append(f"LTS repo:    {report.get('lts_repo') or '(none found)'}")
    lines.append(f"toolchain:   {LTS_LEAN}, formal-conjectures {FC_COMMIT_SHORT}")
    lines.append("")
    rows = report.get("checks") or []
    name_w = max([len(c.get("name") or "") for c in rows] + [5])
    lines.append(f"{'Check':<{name_w}}  {'Status':<6}  Detail")
    lines.append(f"{'-' * name_w}  {'------'}  {'------'}")
    for c in rows:
        detail = re.sub(r"\s+", " ", c.get("detail") or "").strip()
        if len(detail) > 200:
            detail = detail[:197] + "..."
        lines.append(f"{c.get('name', ''):<{name_w}}  {c.get('status', ''):<6}  {detail}")
        if c.get("diff"):
            lines.append(c["diff"])
        if c.get("vacuous"):
            for flag in c["vacuous"]:
                lines.append(f"  vacuous: {flag}")
        if c.get("hits") and c.get("name") in {"banned_tokens", "dedupe"}:
            for hit in c["hits"][:12]:
                if "rule" in hit:
                    lines.append(f"  {hit.get('rule')} at line {hit.get('line')}: {hit.get('text')}")
                else:
                    author = f" @{hit['author']}" if hit.get("author") else ""
                    lines.append(f"  {hit.get('kind')} #{hit.get('number')}{author}: {hit.get('title')} {hit.get('url') or ''}".rstrip())
    failed = [c for c in rows if c.get("status") == "FAIL"]
    skipped = [c for c in rows if c.get("status") == "SKIP"]
    lines.append("")
    if failed:
        lines.append(f"RESULT  FAIL  {len(failed)} check(s) failed, {len(skipped)} skipped")
    else:
        lines.append(f"RESULT  PASS  0 failed, {len(skipped)} skipped")
    lines.append("A PASS means the file cleared these gates. It is not a claim the problem is proved.")
    return "\n".join(lines) + "\n"


def cmd(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="humanlean lts-precheck",
        description="Pre-PR checker for Left to Solve submissions.",
    )
    parser.add_argument("file", help="Lean submission (usually proofs/<id>.lean)")
    parser.add_argument("problem_id", help="LTS problem id")
    parser.add_argument("--lts-repo", default=None, help="Path to a local lefttosolve2/open-math-agents clone")
    parser.add_argument("--json", action="store_true", help="Print the report as JSON")
    args = parser.parse_args(argv)
    report = run(Path(args.file), args.problem_id, Path(args.lts_repo) if args.lts_repo else None)
    if args.json:
        print(json.dumps(report, indent=2, default=str))
    else:
        sys.stdout.write(format_table(report))
    if report.get("error") and not report.get("checks"):
        return 2
    failed = [c for c in report.get("checks") or [] if c.get("status") == "FAIL"]
    return 1 if failed else 0
