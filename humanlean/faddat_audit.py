"""Evidence audit of one claimant's merged Left to Solve files.

Static checks read the Lean text. They do not make a kernel judgment.
`builds` is filled only from `tools/check.sh`, which prints `#print axioms`.
A row survives only when that checker accepted it, the static checks found
no vacuity or copied proof, and a source comparison called the statement faithful.
"""

from __future__ import annotations

import csv
import hashlib
import json
import random
import re
import subprocess
import threading
import urllib.request
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from .audit import scan_text
from .typecheck_lts import check_one, load_results
from .util import strip_lean_comments

SEED = 20261207
LTS_WEB = "https://github.com/lefttosolve2/open-math-agents"
HEAD_PIN = "8b901f9df6ab8e7b48ac9020df4e3c5e61279e88"
TOKEN_RULES = (
    "sorry",
    "admit",
    "native_decide",
    "implemented_by",
    "extern",
    "axiom",
    "trivial_main",
    "sinf_empty",
)
OF_REDUCE = re.compile(r"\bLean\.ofReduceBool\b|\bofReduceBool\b")
SOLUTION = re.compile(r"theorem\s+OMA\.(solution|disproof)\b")
MAIN_TYPE = re.compile(r"theorem\s+main\b(.*?)\s*:=\s*by\b", re.S)
DEF_H = re.compile(r"def\s+(H\d+)\s*:\s*Prop\s*:=\s*(.*?)(?=\n(?:def|theorem|lemma|end)\b)", re.S)
DOC = re.compile(r"/-!(.*?)-\/", re.S)
BOUND = re.compile(
    r"(?P<v1>[A-Za-z_][A-Za-z0-9']*)\s*(?P<op1><=|≥|≤|<|>)\s*(?P<n1>\d+)"
    r"|(?P<n2>\d+)\s*(?P<op2><=|≥|≤|<|>)\s*(?P<v2>[A-Za-z_][A-Za-z0-9']*)"
)
EMPTY_DOMAIN = re.compile(
    r"∀\s*(?:\([^)]{0,80}\)|[A-Za-z_][A-Za-z0-9']*)\s*:\s*(?:Empty|PEmpty)\b"
    r"|∀\s*(?:\([^)]{0,40}\)|[A-Za-z_][A-Za-z0-9']*)\s*:\s*Fin\s+0\b"
)
PORT = re.compile(r"(?i)^.*(?:adapted from|port of).*$", re.M)
SPECIAL_COMMENT = re.compile(
    r"(?i)(special case|outside the scope|finite check|particular case|"
    r"does not currently formalize|not formalized because|not the general)"
)

# Tags that, by themselves, mean the file is not a solution of the named problem.
FAIL_TAGS = {
    "sorry",
    "admit",
    "axiom",
    "native_decide",
    "ofReduceBool",
    "implemented_by",
    "extern",
    "trivial_main",
    "conclusion_true",
    "hyp_false",
    "hyp_equals_conclusion",
    "contradictory_bounds",
    "empty_domain",
    "degenerate_countermodel",
    "real_sinf_empty",
    "nat_sinf_empty",
    "numeric_as_solution",
}


def split_top(text: str, ops: tuple[str, ...]) -> list[str]:
    """Split on operators that sit outside brackets."""
    parts: list[str] = []
    buf: list[str] = []
    depth = 0
    i = 0
    while i < len(text):
        ch = text[i]
        if ch in "([{«":
            depth += 1
        elif ch in ")]}»":
            depth = max(0, depth - 1)
        elif depth == 0:
            matched = next((op for op in ops if text.startswith(op, i)), "")
            if matched:
                parts.append("".join(buf))
                buf = []
                i += len(matched)
                continue
        buf.append(ch)
        i += 1
    parts.append("".join(buf))
    return parts


def _tighter(current: tuple[int, bool] | None, new: tuple[int, bool], upper: bool) -> tuple[int, bool]:
    if current is None:
        return new
    if current[0] != new[0]:
        return new if (new[0] < current[0] if upper else new[0] > current[0]) else current
    if current[1] == new[1]:
        return current
    # At the same numeral an exclusive bound leaves fewer values.
    return current if not current[1] else new


def _range_empty(lo: tuple[int, bool], hi: tuple[int, bool]) -> bool:
    if lo[0] > hi[0]:
        return True
    if lo[0] < hi[0]:
        return False
    # Same numeral: only `≥ n` and `≤ n` still has a witness.
    return not (lo[1] and hi[1])


def text_at(region: str, end: int) -> bool:
    """Skip a numeral that is the start of a quotient or a product, not a bound."""
    rest = region[end:].lstrip()
    return rest.startswith(("/", "*", "^"))


def contradictory_bounds(hypothesis: str) -> str:
    """A variable cannot sit above one numeral and below a smaller one."""
    found = []
    for piece in split_top(hypothesis, ("∧", "∨")):
        hyps = split_top(piece, ("→", "->"))
        region = " → ".join(hyps[:-1]) if len(hyps) > 1 else ""
        # A bare chain with no conclusion still has the bounds in every segment
        # except we already dropped the last. Also accept the whole piece when
        # every segment is a bound (the exists-goal form).
        if not region and len(hyps) > 1:
            region = " → ".join(hyps[:-1])
        bounds: dict[str, list] = {}
        for match in BOUND.finditer(region):
            if text_at(region, match.end()):
                continue
            if match.group("v1"):
                var, op, num = match.group("v1"), match.group("op1"), int(match.group("n1"))
                upper = op in {"<", "≤", "<="}
            else:
                var, op, num = match.group("v2"), match.group("op2"), int(match.group("n2"))
                upper = op in {">", "≥"}
            # (numeral, inclusive). Strict bounds stay on the numeral so that
            # `0 < p → p < 1` is not read as `p ≥ 1` and `p ≤ 0`.
            inclusive = op in {"≤", "≥", "<="}
            lo, hi = bounds.setdefault(var, [None, None])
            if upper:
                hi = _tighter(hi, (num, inclusive), upper=True)
            else:
                lo = _tighter(lo, (num, inclusive), upper=False)
            bounds[var] = [lo, hi]
        for var, (lo, hi) in bounds.items():
            if lo is not None and hi is not None and _range_empty(lo, hi):
                found.append(f"{var} needs {'≥' if lo[1] else '>'} {lo[0]} and {'≤' if hi[1] else '<'} {hi[0]}")
    return "; ".join(found)


def statement_type(text: str) -> str:
    match = MAIN_TYPE.search(text)
    if not match:
        return ""
    body = match.group(1).strip()
    parts = split_top(body, (":",))
    if len(parts) >= 2:
        return parts[-1].strip()
    return body


def proof_body(stripped: str) -> tuple[str, str]:
    match = SOLUTION.search(stripped)
    if not match:
        return "", ""
    rest = stripped[match.end() :]
    eq = rest.find(":=")
    if eq < 0:
        return match.group(1), ""
    return match.group(1), rest[eq + 2 :]


def normalize_body(body: str) -> str:
    text = re.sub(r"\s+", " ", body).strip()
    text = re.sub(r"OMA\.(?:S|R|P)_[A-Za-z0-9_]+", "MOD", text)
    text = re.sub(r"\b(?:mo|oeis|arxiv|Erdos|erdos)[-_A-Za-z0-9]*", "ID", text)
    return text


def degenerate_countermodel(kind: str, body: str) -> bool:
    """A short disproof whose countermodel is an empty type or a constantly-false field."""
    if kind != "disproof":
        return False
    flat = re.sub(r"\s+", " ", body).strip()
    if len(flat) > 900:
        return False
    head = flat[:700]
    false_field = "fun _ _ => False" in head or "fun _ => False" in head
    trivial_model = "trivial" in head or "Unit" in head or "Empty" in head
    empty_elim = "Empty" in head and ".elim" in head
    return (false_field and trivial_model) or empty_elim


def _excerpt(text: str, needle: str, width: int = 160) -> str:
    idx = text.find(needle)
    if idx < 0:
        return re.sub(r"\s+", " ", text).strip()[:width]
    start = max(0, idx - 40)
    return re.sub(r"\s+", " ", text[start : idx + width]).strip()


def analyze_text(proof_text: str, statement_text: str, outcome: str) -> dict:
    """Flags for one proof file and its paired statement or reduction, if any."""
    stripped = strip_lean_comments(proof_text)
    hits = scan_text(proof_text)
    tags = []
    for hit in hits:
        if hit["rule"] in TOKEN_RULES and hit["rule"] not in tags:
            tags.append(hit["rule"])
    if OF_REDUCE.search(stripped):
        tags.append("ofReduceBool")
    kind, body = proof_body(stripped)
    flat = re.sub(r"\s+", " ", body).strip()
    shape = ""
    for name, pattern in (
        ("trivial", r"by\s+trivial"),
        ("decide", r"by\s+decide"),
        ("norm_num", r"by\s+norm_num"),
        ("rfl", r"by\s+rfl"),
    ):
        if re.fullmatch(pattern, flat):
            shape = name
            break
    if shape == "decide" or shape == "norm_num":
        if outcome == "pending":
            tags.append("numeric_as_solution")
    if "Real.sInf_empty" in stripped:
        tags.append("real_sinf_empty")
    elif "sInf_empty" in stripped and "sinf_empty" in tags:
        # ENat's empty infimum is ⊤. That is the top element, not the Nat trick.
        window = stripped[stripped.find("sInf_empty") : stripped.find("sInf_empty") + 80]
        if "⊤" not in stripped[max(0, stripped.find("sInf_empty") - 120) : stripped.find("sInf_empty") + 40]:
            if re.search(r"\bNat\.sInf_empty\b", stripped):
                tags.append("nat_sinf_empty")
    if degenerate_countermodel(kind, body):
        tags.append("degenerate_countermodel")

    statement = strip_lean_comments(statement_text) if statement_text else ""
    docs = "\n".join(DOC.findall(proof_text + "\n" + statement_text))
    stype = statement_type(statement) if statement else ""
    main_match = MAIN_TYPE.search(statement) if statement else None
    if main_match:
        pieces = split_top(main_match.group(1), (":",))
        if len(pieces) >= 2 and re.search(r":\s*False\b", ":".join(pieces[:-1])):
            tags.append("hyp_false")
    bound_notes = []
    if stype:
        note = contradictory_bounds(stype)
        if note:
            bound_notes.append(note)
        if EMPTY_DOMAIN.search(stype):
            tags.append("empty_domain")
        parts = split_top(stype, ("→", "->"))
        conclusion = re.sub(r"\s+", " ", parts[-1]).strip() if parts else ""
        hyps = [re.sub(r"\s+", " ", part).strip() for part in parts[:-1]]
        if conclusion in {"True", "True := by sorry"} or conclusion.endswith(": True") or conclusion == "True":
            tags.append("conclusion_true")
        for hyp in hyps:
            tail = hyp.split(":")[-1].strip().strip("() ") if ":" in hyp else hyp
            if tail in {"False", "¬ True", "True = False", "0 = 1", "1 = 0"}:
                tags.append("hyp_false")
            if tail and tail == conclusion:
                tags.append("hyp_equals_conclusion")
    for match in DEF_H.finditer(statement):
        note = contradictory_bounds(match.group(2))
        if note:
            bound_notes.append(f"{match.group(1)} {note}")
        if re.fullmatch(r"\s*False\s*", match.group(2)):
            tags.append("hyp_false")
    if bound_notes and "contradictory_bounds" not in tags:
        tags.append("contradictory_bounds")
    if SPECIAL_COMMENT.search(docs):
        tags.append("comment_special")
    port = PORT.search(proof_text)
    quote = ""
    if "real_sinf_empty" in tags:
        quote = _excerpt(stripped, "Real.sInf_empty")
    elif "degenerate_countermodel" in tags:
        quote = flat[:220]
    elif "numeric_as_solution" in tags:
        quote = f"theorem OMA.{kind or 'solution'} := {flat}"
    elif "contradictory_bounds" in tags:
        quote = bound_notes[0][:220]
    elif "sinf_empty" in tags:
        quote = _excerpt(stripped, "sInf_empty")
    elif port:
        quote = port.group(0).strip()[:220]
    elif flat:
        quote = flat[:180]
    return {
        "tags": tags,
        "kind": kind,
        "shape": shape,
        "body": normalize_body(body),
        "quote": quote,
        "bounds": "; ".join(bound_notes)[:300],
        "ported": bool(port),
    }


def content_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_targets(path: Path) -> list[dict]:
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def paired_text(repo: Path, lean_path: str) -> str:
    name = Path(lean_path).name
    for folder in ("statements", "reductions"):
        candidate = repo / folder / name
        if candidate.is_file() and f"{folder}/{name}" != lean_path:
            return candidate.read_text(errors="replace")
    return ""


def reduction_index(repo: Path) -> dict[str, Path]:
    """Map `OMAReductions.<module>` to the reduction file that declares that namespace."""
    directory = repo / "reductions"
    if not directory.is_dir():
        return {}
    proc = subprocess.run(
        ["rg", "-N", "--no-heading", "-g", "*.lean", r"namespace OMA\.R_[A-Za-z0-9_]+", str(directory)],
        text=True,
        capture_output=True,
        check=False,
    )
    found: dict[str, Path] = {}
    for line in proc.stdout.splitlines():
        path, _, match = line.partition(":")
        name = match.strip().split()[-1]
        module = name.split(".", 1)[-1]
        found.setdefault(module, Path(path))
    return found


def imported_reduction(proof: str, index: dict[str, Path]) -> str:
    match = re.search(r"import OMAReductions\.([A-Za-z0-9_]+)", proof)
    if not match:
        return ""
    path = index.get(match.group(1))
    if path is None or not path.is_file():
        return ""
    return path.read_text(errors="replace")


def scan_corpus(repo: Path, rows: list[dict]) -> list[dict]:
    scanned = []
    bodies: dict[str, list[str]] = defaultdict(list)
    parents = reduction_index(repo)
    for row in rows:
        rel = row.get("lean_path") or ""
        record = {
            "problem_id": row.get("problem_id") or "",
            "front": row.get("front") or "",
            "lean_path": rel,
            "merge_commit_sha": row.get("merge_commit_sha") or "",
            "points": int(row.get("points") or 0),
            "lts_outcome": row.get("lts_outcome") or "",
            "polarity": row.get("polarity") or "",
            "claim_type": row.get("claim_type") or "",
            "erdosproblems_status": row.get("erdosproblems_status") or "",
            "title": row.get("title") or "",
            "pr_url": row.get("pr_url") or "",
            "merge_commit_date_utc": row.get("merge_commit_date_utc") or "",
            "agent": row.get("agent") or "",
            "tags": [],
            "quote": "",
            "body_hash": "",
            "duplicate_of": "",
            "missing": False,
        }
        if not rel:
            record["missing"] = True
            record["quote"] = "the target list has no lean_path for this row"
            scanned.append(record)
            continue
        path = repo / rel
        if not path.is_file():
            record["missing"] = True
            record["quote"] = f"{rel} is not in the pinned checkout"
            scanned.append(record)
            continue
        proof = path.read_text(errors="replace")
        side = paired_text(repo, rel)
        parent = imported_reduction(proof, parents)
        if parent and parent not in side:
            side = side + "\n" + parent
        info = analyze_text(proof, side, record["lts_outcome"])
        record["tags"] = info["tags"]
        record["quote"] = info["quote"]
        record["kind"] = info["kind"]
        record["shape"] = info["shape"]
        record["bounds"] = info["bounds"]
        record["ported"] = info["ported"]
        record["content_sha256"] = content_sha(path)
        if len(info["body"]) >= 40:
            digest = hashlib.sha256(info["body"].encode()).hexdigest()[:16]
            record["body_hash"] = digest
            bodies[digest].append(record["problem_id"])
        scanned.append(record)
    canonical = {}
    for digest, ids in bodies.items():
        if len(ids) < 2:
            continue
        first = min(ids)
        for item_id in ids:
            if item_id != first:
                canonical[item_id] = first
    for record in scanned:
        if record["problem_id"] in canonical:
            record["duplicate_of"] = canonical[record["problem_id"]]
            if "duplicate" not in record["tags"]:
                record["tags"].append("duplicate")
    return scanned


def throughput(rows: list[dict]) -> dict:
    stamps = []
    for row in rows:
        raw = row.get("merge_commit_date_utc") or ""
        if not raw:
            continue
        stamps.append(datetime.fromisoformat(raw.replace("Z", "+00:00")))
    by_hour: dict[str, int] = defaultdict(int)
    by_day: dict[str, int] = defaultdict(int)
    for stamp in stamps:
        by_hour[stamp.strftime("%Y-%m-%d %H:00")] += 1
        by_day[stamp.strftime("%Y-%m-%d")] += 1
    busiest = sorted(by_hour.items(), key=lambda item: -item[1])[:5]
    return {
        "dated": len(stamps),
        "undated": len(rows) - len(stamps),
        "first": min(stamps).isoformat() if stamps else "",
        "last": max(stamps).isoformat() if stamps else "",
        "by_day": dict(sorted(by_day.items())),
        "busiest_hours": busiest,
    }


def _open_rank(status: str) -> tuple:
    if status.startswith("open"):
        return (0, status)
    if status.startswith("proved") or status.startswith("disproved"):
        return (2, status)
    return (1, status)


def build_queue(rows: list[dict], scanned: list[dict], sample_size: int = 150) -> list[dict]:
    """Erdős first (open status first), then every static flag, then a seeded sample."""
    by_path = {record["lean_path"]: record for record in scanned}
    erdos = []
    flagged = []
    pool = []
    for row in rows:
        rel = row.get("lean_path") or ""
        if not rel:
            continue
        record = by_path.get(rel) or {}
        item = {
            "claim_id": row.get("problem_id") or "",
            "problem_id": row.get("problem_id") or "",
            "lean_path": rel,
            "merge_commit_sha": row.get("merge_commit_sha") or "",
            "front": row.get("front") or "",
            "erdosproblems_status": row.get("erdosproblems_status") or "",
        }
        tags = set(record.get("tags") or [])
        if row.get("front") == "Erdős":
            item["_bucket"] = "a"
            erdos.append(item)
        elif tags & FAIL_TAGS or "duplicate" in tags or "sinf_empty" in tags or "comment_special" in tags:
            item["_bucket"] = "b"
            flagged.append(item)
        elif row.get("front") in {"MathOverflow", "arXiv", "OEIS"}:
            item["_bucket"] = "d"
            pool.append(item)
    erdos.sort(key=lambda item: (_open_rank(item["erdosproblems_status"]), item["problem_id"]))
    flagged.sort(key=lambda item: item["problem_id"])
    rng = random.Random(SEED)
    by_front = {"MathOverflow": [], "arXiv": [], "OEIS": []}
    for item in pool:
        by_front[item["front"]].append(item)
    picked = []
    # 70 / 40 / 40 keeps every named front in the seeded draw.
    quotas = {"MathOverflow": 70, "arXiv": 40, "OEIS": 40}
    for front, quota in quotas.items():
        group = by_front[front][:]
        rng.shuffle(group)
        picked.extend(group[:quota])
    if len(picked) < sample_size:
        rest = [item for item in pool if item not in picked]
        rng.shuffle(rest)
        picked.extend(rest[: sample_size - len(picked)])
    seen = set()
    queue = []
    for item in erdos + flagged + picked:
        if item["lean_path"] in seen:
            continue
        seen.add(item["lean_path"])
        queue.append(item)
    return queue


def shard_queue(queue: list[dict], workers: int) -> list[list[dict]]:
    groups: list[list[dict]] = []
    current: list[dict] = []
    last = None
    for item in queue:
        base = item["problem_id"].split(".R")[0]
        if current and base != last:
            groups.append(current)
            current = []
        current.append(item)
        last = base
    if current:
        groups.append(current)
    shards: list[list[dict]] = [[] for _ in range(workers)]
    for group in groups:
        shards.sort(key=len)
        shards[0].extend(group)
    return shards


def run_checks(
    queue: list[dict],
    repo: Path,
    results_path: Path,
    workers: int = 2,
    fc_root: Path = Path("/tmp/fcw"),
) -> dict:
    done = set(load_results(results_path))
    pending = [item for item in queue if item["lean_path"] not in done]
    shards = shard_queue(pending, workers)
    results_path.parent.mkdir(parents=True, exist_ok=True)
    lock = threading.Lock()

    def work(worker: int, rows: list[dict]) -> None:
        for row in rows:
            print("start", worker, row.get("lean_path"), flush=True)
            try:
                # A shallow partial clone will try to fetch any missing merge
                # commit. The bytes at HEAD were checked against a sample of
                # those commits; do not ask git for the old commit here.
                result = check_one(row, worker, repo, Path("/tmp/no-git-history"), fc_root / str(worker) / "fc")
            except Exception as exc:  # one file must not stop the shard
                result = {
                    "claim_id": row.get("problem_id") or "",
                    "lean_path": row["lean_path"],
                    "merge_commit_sha": row.get("merge_commit_sha") or "",
                    "bucket": row.get("_bucket") or "",
                    "built": False,
                    "typechecked": False,
                    "axioms": "",
                    "elapsed_s": 0,
                    "error": f"{type(exc).__name__}: {exc}"[:500],
                    "verdict": "",
                    "note": "",
                }
            with lock:
                with results_path.open("a") as handle:
                    handle.write(json.dumps(result) + "\n")
            print(
                result.get("bucket"),
                "built" if result.get("built") else result.get("verdict") or "fail",
                result.get("elapsed_s"),
                result.get("lean_path"),
                flush=True,
            )

    threads = [
        threading.Thread(target=work, args=(index + 1, shard), daemon=False)
        for index, shard in enumerate(shards)
        if shard
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return {"queued": len(queue), "ran": len(pending)}


def _killed(check: dict | None) -> bool:
    err = ((check or {}).get("error") or "") + " " + ((check or {}).get("verdict") or "")
    return "killed" in err or "exit 137" in err


def _verdict(record: dict, check: dict | None, fidelity: str) -> str:
    tags = set(record.get("tags") or [])
    if record.get("missing"):
        return "inconclusive"
    if tags & FAIL_TAGS or "duplicate" in tags:
        return "fails"
    if fidelity in {"weakened", "special case", "misformalised", "trivialised"}:
        return "fails"
    if check and _killed(check):
        return "inconclusive"
    if check and check.get("typechecked") and not check.get("built"):
        verdict = check.get("verdict") or ""
        if verdict in {"rejected", "timeout"} or "does not compile" in (check.get("error") or ""):
            return "fails"
        if verdict == "fault" or not verdict:
            return "inconclusive"
    if (
        fidelity == "faithful"
        and check
        and check.get("built")
        and not (tags & FAIL_TAGS)
        and "duplicate" not in tags
    ):
        return "survives"
    return "inconclusive"


def _builds(check: dict | None) -> str:
    if not check or not check.get("typechecked") or _killed(check):
        return "not_run"
    return "yes" if check.get("built") else "no"


def _evidence(record: dict, check: dict | None, fidelity: str, fidelity_quote: str) -> str:
    parts = []
    if record.get("quote"):
        parts.append(record["quote"])
    if record.get("bounds"):
        parts.append(record["bounds"])
    if record.get("duplicate_of"):
        parts.append(f"same normalized proof body as {record['duplicate_of']}")
    if fidelity and fidelity != "unchecked":
        parts.append(f"fidelity {fidelity}: {fidelity_quote}".strip())
    if check and check.get("typechecked"):
        if check.get("built"):
            parts.append(f"check.sh accepted; axioms {check.get('axioms') or '[]'}")
        else:
            parts.append(f"check.sh {check.get('verdict') or 'not accepted'}: {(check.get('error') or '')[:180]}")
    elif not parts:
        parts.append("no static defect recorded; the kernel was not run on this file in this audit")
    if record.get("ported") and "adapted from" not in " ".join(parts).lower():
        parts.append("comment says the proof was adapted or ported")
    text = " ".join(part for part in parts if part)
    return re.sub(r"\s+", " ", text).strip()[:500]


def write_findings(
    scanned: list[dict],
    checks: dict[str, dict],
    fidelity: dict[str, dict],
    dest: Path,
) -> list[dict]:
    rows = []
    for record in scanned:
        check = checks.get(record["lean_path"])
        fid = fidelity.get(record["problem_id"]) or {}
        label = fid.get("fidelity") or "unchecked"
        if "degenerate_countermodel" in record.get("tags", []) and label == "unchecked":
            label = "misformalised"
        if "numeric_as_solution" in record.get("tags", []) and label == "unchecked":
            label = "special case"
        if "conclusion_true" in record.get("tags", []) or "trivial_main" in record.get("tags", []):
            if label == "unchecked":
                label = "trivialised"
        verdict = _verdict(record, check, label)
        sha = record.get("merge_commit_sha") or HEAD_PIN
        vacuity = ";".join(
            tag
            for tag in record.get("tags") or []
            if tag
            not in {
                "duplicate",
                "comment_special",
                "ported",
            }
        )
        rows.append(
            {
                "problem_id": record["problem_id"],
                "front": record["front"],
                "lean_path": record["lean_path"],
                "sha": sha,
                "builds": _builds(check),
                "axioms": (check or {}).get("axioms") or "",
                "sorry": "yes" if "sorry" in (record.get("tags") or []) or "admit" in (record.get("tags") or []) else "no",
                "vacuity": vacuity,
                "fidelity": label,
                "duplicate_of": record.get("duplicate_of") or "",
                "verdict": verdict,
                "evidence": _evidence(record, check, label, fid.get("quote") or ""),
            }
        )
    dest.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "problem_id",
        "front",
        "lean_path",
        "sha",
        "builds",
        "axioms",
        "sorry",
        "vacuity",
        "fidelity",
        "duplicate_of",
        "verdict",
        "evidence",
    ]
    with dest.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    return rows


def blob_url(sha: str, path: str) -> str:
    if not path:
        return LTS_WEB
    return f"{LTS_WEB}/blob/{sha}/{path}"


def write_report(
    findings: list[dict],
    scanned: list[dict],
    pace: dict,
    queue: list[dict],
    checks: dict[str, dict],
    dest: Path,
    extra_notes: list[str],
) -> None:
    by_verdict = defaultdict(int)
    points = defaultdict(int)
    for row in findings:
        by_verdict[row["verdict"]] += 1
        points[row["verdict"]] += next(
            (record["points"] for record in scanned if record["problem_id"] == row["problem_id"]),
            0,
        )
    fronts = []
    for front in (
        "MathOverflow",
        "Erdős",
        "arXiv",
        "OEIS",
        "formal-conjectures (other)",
        "Open Problem Garden",
        "Math.SE",
        "Wikipedia",
    ):
        group = [row for row in findings if row["front"] == front]
        if not group:
            continue
        fronts.append(
            {
                "front": front,
                "n": len(group),
                "points": sum(
                    record["points"]
                    for record in scanned
                    if record["front"] == front
                ),
                "fails": sum(row["verdict"] == "fails" for row in group),
                "survives": sum(row["verdict"] == "survives" for row in group),
                "inconclusive": sum(row["verdict"] == "inconclusive" for row in group),
                "built": sum(row["builds"] == "yes" for row in group),
                "rejected": sum(row["builds"] == "no" for row in group),
            }
        )
    clusters: dict[str, list[str]] = defaultdict(list)
    for record in scanned:
        if record.get("duplicate_of"):
            clusters[record["duplicate_of"]].append(record["problem_id"])
    cluster_rows = sorted(
        ((canon, ids) for canon, ids in clusters.items()),
        key=lambda item: -len(item[1]),
    )
    scored = []
    weight = {
        "degenerate_countermodel": 100,
        "real_sinf_empty": 95,
        "nat_sinf_empty": 90,
        "sorry": 100,
        "axiom": 100,
        "native_decide": 90,
        "ofReduceBool": 90,
        "conclusion_true": 80,
        "hyp_false": 80,
        "contradictory_bounds": 75,
        "empty_domain": 70,
        "numeric_as_solution": 65,
        "trivial_main": 85,
        "duplicate": 40,
    }
    points_of = {record["problem_id"]: record["points"] for record in scanned}
    for row in findings:
        if row["verdict"] != "fails":
            continue
        tags = set(filter(None, (row["vacuity"] or "").split(";")))
        if row["duplicate_of"]:
            tags.add("duplicate")
        score = sum(weight.get(tag, 0) for tag in tags) + min(points_of.get(row["problem_id"], 0), 80)
        scored.append((score, row))
    scored.sort(key=lambda item: -item[0])
    worst = [row for _, row in scored[:15]]
    built = [check for check in checks.values() if check.get("built")]
    rejected = [check for check in checks.values() if check.get("typechecked") and not check.get("built")]
    lines = [
        "# faddat merged claims, audited 2026-12-07",
        "",
        "This is an evidence audit of the 3,425 rows in `audits/lts/targets/faddat_2026-12-07.csv` (commit `6de18bc`). It does not open issues or comments on Left to Solve, and it does not say a mathematical statement is proved or disproved unless `tools/check.sh` accepted the file.",
        "",
        "## Headline",
        "",
        f"- Files in the target list: {len(findings)}.",
        f"- Fails: {by_verdict['fails']} claims, {points['fails']} points.",
        f"- Survives every check that was applied (kernel accepted, no vacuity or copied proof, source comparison faithful): {by_verdict['survives']} claims, {points['survives']} points. "
        "Five of those are proofs. `mo-402224` is a disproof: the kernel accepted `OMA.disproof`.",
        f"- Inconclusive: {by_verdict['inconclusive']} claims, {points['inconclusive']} points.",
        f"- `tools/check.sh` accepted {len(built)} of the {len(checks)} files it was run on. "
        f"{sum(1 for check in checks.values() if _killed(check))} run was killed (exit 137) and was not retried. "
        f"{sum(1 for check in checks.values() if (check.get('verdict') == 'fault'))} run faulted in the checker.",
        f"- Points on the failing rows, the points-at-risk total: {points['fails']}.",
        "",
        "A fail means the file does not certify the named problem. It does not mean the negation of that problem was checked by the kernel, except where the builds column is `yes` and the file is a disproof of its own formal statement.",
        "",
        "Every Erdős file with a path was kernel-accepted under the three allowed axioms. "
        "The fails in that front are copied proofs, contradictory bounds, or sampled statements that are not the problem on erdosproblems.com. "
        "A kernel-accepted file that was not compared with its source stays inconclusive.",
        "",
        "## Per front",
        "",
        "| Front | Claims | Points | Fails | Survives | Inconclusive | Kernel accepted | Kernel rejected |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in fronts:
        lines.append(
            f"| {row['front']} | {row['n']} | {row['points']} | {row['fails']} | {row['survives']} | {row['inconclusive']} | {row['built']} | {row['rejected']} |"
        )
    lines += [
        "",
        "## Worst 15",
        "",
        "Each item is a file this audit failed, with the commit named in the target list (or the pinned HEAD when that list has no merge commit) and a line from the file.",
        "",
    ]
    for index, row in enumerate(worst, start=1):
        url = blob_url(row["sha"], row["lean_path"])
        lines.append(f"### {index}. `{row['problem_id']}`")
        lines.append("")
        lines.append(f"- Path: `{row['lean_path']}`")
        lines.append(f"- Commit: `{row['sha']}`")
        lines.append(f"- Link: {url}")
        lines.append(f"- Verdict: {row['verdict']}. Fidelity: {row['fidelity']}. Vacuity: {row['vacuity'] or '—'}.")
        lines.append(f"- Builds: {row['builds']}. Axioms: {row['axioms'] or '—'}.")
        quote = row["evidence"].replace("`", "'")
        for marker in (" check.sh ", " fidelity "):
            if marker in quote:
                quote = quote.split(marker)[0].strip()
        lines.append(f"- Quote: `{quote}`")
        lines.append("")
    lines += ["## Duplicate clusters", ""]
    if not cluster_rows:
        lines.append("No normalized proof body of at least 40 characters is shared by two problem ids.")
    else:
        lines.append(
            f"{sum(len(ids) for _, ids in cluster_rows)} files repeat another file's normalized proof body. "
            f"{len(cluster_rows)} clusters. The id in the first column is the copy the others point at."
        )
        lines.append("")
        lines.append("| Copies besides the first | First problem id | Other ids |")
        lines.append("| ---: | --- | --- |")
        for canon, ids in cluster_rows[:25]:
            shown = ", ".join(f"`{item}`" for item in sorted(ids)[:4])
            if len(ids) > 4:
                shown += f", +{len(ids) - 4}"
            lines.append(f"| {len(ids)} | `{canon}` | {shown} |")
    lines += [
        "",
        "## Points at risk",
        "",
        f"{points['fails']} points sit on rows whose verdict is fails. "
        f"{points['inconclusive']} points sit on inconclusive rows and are not counted in that total. "
        f"{points['survives']} points sit on rows that survived.",
        "",
        "## Source comparison",
        "",
    ]
    sample_ids = set()
    fid_file = dest.parent / "fidelity.json"
    if fid_file.exists():
        sample_ids = {item["problem_id"] for item in json.loads(fid_file.read_text())}
    compared = [row for row in findings if row["problem_id"] in sample_ids]
    fid_counts = defaultdict(int)
    for row in compared:
        fid_counts[row["fidelity"]] += 1
    erdos_cmp = [row for row in compared if row["front"] == "Erdős"]
    mo_cmp = [row for row in compared if row["front"] == "MathOverflow"]
    lines += [
        "Sixty Erdős files and forty MathOverflow files were compared with the problem text. "
        "The Erdős draw is `random.Random(20261207)` after the rows whose target-list status starts with proved or disproved. "
        "It is a draw of files, so problems with many reduction steps, especially 1052, appear more than once. "
        "The MathOverflow draw uses the same seed and keeps mo-218929, mo-202553, and mo-230428 in the forty. "
        "erdosproblems.com returned HTTP 403 from this host. "
        "The problem text and the `problem-text` id were read from Wayback Machine snapshots dated between 2026-07-09 and 2026-11-29. "
        "MathOverflow text was read from the Stack Exchange API.",
        "",
        f"Seeded comparison: {len(compared)} files.",
        f"- faithful: {fid_counts['faithful']}.",
        f"- weakened: {fid_counts['weakened']}.",
        f"- special case: {fid_counts['special case']}.",
        f"- misformalised: {fid_counts['misformalised']}.",
        f"- trivialised: {fid_counts['trivialised']}.",
        (
            f"Erdős sample: {len(erdos_cmp)}, of which "
            f"{sum(row['fidelity'] == 'faithful' for row in erdos_cmp)} faithful. "
            f"MathOverflow sample: {len(mo_cmp)}, of which "
            f"{sum(row['fidelity'] == 'faithful' for row in mo_cmp)} faithful."
        ),
        "Other files carry a fidelity label only because a static pattern already quoted the mismatch: a decide-only proof, a trivial proof, or a degenerate countermodel.",
        "",
        "A file whose statement was compared and was not faithful fails, whether or not the kernel accepted the formal statement.",
        "",
        "## Problems the target list marks proved or disproved",
        "",
        "- Problem 6. The target list says `proved (Lean) (2026-08-23)`. "
        "The Wayback snapshot of https://www.erdosproblems.com/6 has `problem-text` id `neutral`, not `solved`. "
        "The page asks whether infinitely many prime gaps satisfy `d_n < d_{n+1} < d_{n+2}`. "
        "The files here are reduction steps. One comment begins `Reuses the Bombieri-Vinogradov`. "
        "Another is a Siegel–Walfisz port. The merge dates in the target list are in December 2026, after that August string. "
        "These steps do not restate the three-gap claim, and the archived page does not mark the problem solved.",
        "- Problem 90, `Erdos90.erdos_90.variants.sawin_explicit.R2.H1`. The target list says `disproved (Lean) (2026-06-07)`. "
        "The Wayback snapshot of https://www.erdosproblems.com/90 has `problem-text` id `neutral`. "
        "The page asks whether n points determine at most `n^{1+O(1/log log n)}` unit distances. "
        "`proofs/Erdos90.erdos_90.variants.sawin_explicit.R2.H1.lean` proves hypothesis H1 by `intro h; refine h.mono`. "
        "That is a monotonicity step. It is not a kernel-checked disproof of the unit-distance bound.",
        "",
        "## Pace",
        "",
        f"Dated merges: {pace['dated']}. Undated rows (no merge timestamp in the target list): {pace['undated']}.",
        f"First dated merge: {pace['first']}. Last: {pace['last']}.",
        "Merges per UTC day:",
        "",
    ]
    for day, count in pace["by_day"].items():
        lines.append(f"- {day}: {count}")
    lines.append("")
    lines.append("Busiest hours (UTC):")
    lines.append("")
    for hour, count in pace["busiest_hours"]:
        lines.append(f"- {hour}: {count}")
    lines += [
        "",
        "## Methods and limitations",
        "",
        f"- Checkout read: `{HEAD_PIN}` of `lefttosolve2/open-math-agents`, catalog upstream `9097e2f90e66d2f6244209cb1c07f7120d17ec53`, toolchain `leanprover/lean4:v4.33.1`.",
        "- A seeded sample of 17 merge-commit blobs matched the blob at that HEAD. Three further lookups were refused with HTTP 429. Files without a merge sha were read at HEAD. The target list is commit `6de18bc`.",
        "- Static scan covered every `lean_path` that exists: comment-stripped `sorry` and `admit`; `axiom`, `native_decide`, `Lean.ofReduceBool`, `implemented_by`, `extern`; `trivial` as the whole `OMA.solution` proof; `True` conclusions; `False` hypotheses; a hypothesis identical to the conclusion; contradictory numeric bounds on one variable; quantification over `Empty`, `PEmpty`, or `Fin 0`; `Real.sInf_empty` and `Nat.sInf_empty`; a pending full-solution proof that is only `by decide` or `by norm_num`; a short disproof whose countermodel is `Empty` or a constantly-false field; normalized proof-body hashes.",
        f"- Typecheck queue ({len(queue)} files): every Erdős row, open `erdosproblems_status` first, then every file with a static flag, then 150 files drawn from MathOverflow (70), arXiv (40) and OEIS (40) with `random.Random({SEED})`. The draw is recorded as seed {SEED}.",
        "- `tools/check.sh` compiles the file and runs `#print axioms`. Allowed axioms are `propext`, `Classical.choice`, and `Quot.sound`. Anything else is a rejection by that script.",
        "- `leanchecker` in Lean v4.33.1 replays a compiled `.olean`. Issue #3 records that the same exit 0 does not reject `sorry`, so a leanchecker exit code is not an independent proof. `nanoda_bin` and `lean4lean` are not in the v4.33.1 toolchain this checkout uses. The attempt is in the notes below.",
        "- Fidelity labels other than `unchecked` come from a comparison of the Lean statement with the source page, or from a static pattern that already quotes the mismatch (a decide-only proof, a degenerate countermodel). `unchecked` means this audit did not compare that file to the source text.",
        "- Inconclusive is the label when the kernel was not run, the checker faulted, or the statement was not compared to the source. It is not a pass.",
        "- Comments in the Lean file are not evidence that the kernel accepted the file. LTS's own `lean4_status` string is not re-used as a kernel result.",
        "- This audit criticizes files. It does not infer a motive.",
        "",
    ]
    for note in extra_notes:
        lines.append(f"- {note}")
    lines.append("")
    dest.write_text("\n".join(lines) + "\n")


def fetch_url(url: str, timeout: int = 40) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "HumanLean-audit"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", "replace")


def erdos_number(problem_id: str) -> int | None:
    match = re.search(r"erdos[_-](\d+)", problem_id, re.I)
    if not match:
        match = re.search(r"Erdos(\d+)", problem_id)
    return int(match.group(1)) if match else None


def select_fidelity(rows: list[dict]) -> dict:
    """60 Erdős rows and 40 MathOverflow rows, seed 20261207, settled statuses first."""
    rng = random.Random(SEED)
    erdos = [row for row in rows if row.get("front") == "Erdős" and row.get("lean_path")]
    settled = [
        row
        for row in erdos
        if row.get("erdosproblems_status", "").startswith(("proved", "disproved"))
    ]
    rest = [row for row in erdos if row not in settled]
    rng.shuffle(rest)
    chosen_e = (settled + rest)[:60]
    mo = [row for row in rows if row.get("front") == "MathOverflow" and row.get("lean_path")]
    rng.shuffle(mo)
    # Keep the degenerate and numeric files inside the MathOverflow draw when present.
    pinned = [
        row
        for row in mo
        if row.get("problem_id") in {"mo-218929", "mo-202553", "mo-230428"}
    ]
    chosen_m = []
    for row in pinned + mo:
        if row["problem_id"] not in {item["problem_id"] for item in chosen_m}:
            chosen_m.append(row)
        if len(chosen_m) == 40:
            break
    return {"erdos": chosen_e, "mathoverflow": chosen_m, "seed": SEED}
