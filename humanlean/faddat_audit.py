"""Static audit of one claimant's LTS files.

A file fails when the text, after comments are removed, contains a banned
token or a vacuous headline. It does not fail merely because it was not
passed to tools/check.sh. Those rows stay inconclusive.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

from .util import normalize_ws, strip_lean_comments

TOKEN_RES = (
    ("sorry", re.compile(r"\bsorry\b")),
    ("admit", re.compile(r"(?<![\w.'])admit\b")),
    ("native_decide", re.compile(r"\bnative_decide\b")),
    ("ofReduceBool", re.compile(r"\bofReduceBool\b")),
    ("implemented_by", re.compile(r"\bimplemented_by\b")),
    ("extern", re.compile(r"@\[extern\b")),
    ("axiom", re.compile(r"(?m)^[ \t]*(?:(?:public|private|protected|noncomputable|meta)\s+)*axiom\b")),
)
SINF_RE = re.compile(r"\bsInf_empty\b")
FALSE_BINDER = re.compile(r"\(\s*[A-Za-z0-9_']+\s*:\s*False\s*\)")
EMPTY_BINDER = re.compile(r"\(\s*[A-Za-z0-9_']+\s*:\s*(?:Empty|PEmpty|Fin\s+0)\s*\)")
THEOREM_RE = re.compile(
    r"(?m)^(?P<indent>[ \t]*)(?:(?:private|protected|noncomputable|unsafe)\s+)*theorem\s+(?P<name>\S+)"
)
IMPORT_RE = re.compile(r"(?m)^import\s+(\S+)")

# Tokens that mean the kernel was not the whole check, or a premise was added.
FAIL_TOKENS = {
    "sorry",
    "admit",
    "native_decide",
    "ofReduceBool",
    "implemented_by",
    "extern",
    "axiom",
}
# Headline shapes that make the claim true for a reason other than the problem.
FAIL_VACUITY = {
    "true_conclusion",
    "trivial_proof",
    "true_intro",
    "false_hypothesis",
    "assumes_conclusion",
    "empty_type",
    "sinf_empty_headline",
}


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def _window(text: str, match: re.Match[str], radius: int = 90) -> str:
    start = max(0, match.start() - radius)
    end = min(len(text), match.end() + radius)
    return normalize_ws(text[start:end])[:240]


def split_arrows(type_str: str) -> list[str]:
    """Split a Lean type on top-level → and ->."""
    parts: list[str] = []
    buf: list[str] = []
    depth = 0
    i = 0
    while i < len(type_str):
        char = type_str[i]
        if char in "([{":
            depth += 1
        elif char in ")]}":
            depth = max(0, depth - 1)
        if depth == 0 and type_str.startswith("→", i):
            parts.append("".join(buf).strip())
            buf = []
            i += 1
            continue
        if depth == 0 and type_str.startswith("->", i):
            parts.append("".join(buf).strip())
            buf = []
            i += 2
            continue
        buf.append(char)
        i += 1
    parts.append("".join(buf).strip())
    return [part for part in parts if part]


def _skip_binders(text: str, start: int) -> tuple[str, int]:
    """Return (type, index of ':=') for a theorem whose name ends at start."""
    n = len(text)
    i = start
    depth = 0
    last_colon = None
    while i < n:
        char = text[i]
        if char in "([{":
            depth += 1
        elif char in ")]}":
            depth = max(0, depth - 1)
        elif text.startswith(":=", i) and depth == 0:
            if last_colon is None:
                return "", i
            return text[last_colon + 1 : i].strip(), i
        elif char == ":" and depth == 0:
            last_colon = i
        i += 1
    return "", n


def _rank(name: str) -> int | None:
    base = name.split(".")[-1].strip("«»")
    if base == "solution":
        return 0
    if base == "disproof":
        return 1
    if base == "main":
        return 2
    return None


def headlines(stripped: str) -> list[dict]:
    found = []
    matches = list(THEOREM_RE.finditer(stripped))
    for index, match in enumerate(matches):
        rank = _rank(match.group("name"))
        if rank is None:
            continue
        type_str, assign = _skip_binders(stripped, match.end())
        next_at = matches[index + 1].start() if index + 1 < len(matches) else len(stripped)
        proof = stripped[assign + 2 : next_at] if assign < len(stripped) and stripped.startswith(":=", assign) else ""
        found.append(
            {
                "name": match.group("name"),
                "rank": rank,
                "type": normalize_ws(type_str),
                "preamble": stripped[match.end() : assign],
                "proof": proof.strip(),
                "line": stripped.count("\n", 0, match.start()) + 1,
            }
        )
    return found


def pick_headline(items: list[dict]) -> dict | None:
    if not items:
        return None
    best = min(item["rank"] for item in items)
    chosen = [item for item in items if item["rank"] == best]
    return chosen[-1]


def proof_kind(proof: str) -> str:
    text = normalize_ws(proof)
    if re.fullmatch(r"(?:by\s+)?trivial", text):
        return "trivial"
    if re.fullmatch(r"by\s+exact\s+trivial", text) or re.fullmatch(r"exact\s+trivial", text):
        return "trivial"
    if "True.intro" in text and len(text) < 160:
        return "true_intro"
    if re.fullmatch(r"(?:by\s+)?(?:native_)?decide", text):
        return "decide"
    if re.fullmatch(r"(?:by\s+exact\s+\S+|exact\s+\S+|\S+)", text):
        return "adapter"
    return "other"


def normalize_for_dup(text: str) -> str:
    text = re.sub(r"OMA\.[A-Za-z0-9_.«»]+", "OMA.ID", text)
    text = re.sub(r"\b\d+\b", "0", text)
    return normalize_ws(text)


def scan_source(text: str) -> dict:
    """Comment-stripped tokens, headline shape, and hashes. No verdict yet."""
    stripped = strip_lean_comments(text)
    tokens = []
    quotes = []
    for name, pat in TOKEN_RES:
        match = pat.search(stripped)
        if match:
            tokens.append(name)
            quotes.append(f"{name}: { _window(stripped, match) }")
    sinf = SINF_RE.search(stripped)
    headline = pick_headline(headlines(stripped))
    vacuity: list[str] = []
    if sinf:
        vacuity.append("sinf_empty")
        quotes.append(f"sinf_empty: {_window(stripped, sinf)}")
    fidelity = ""
    kind = "none"
    type_str = ""
    proof = ""
    line = ""
    name = ""
    if headline:
        name = headline["name"]
        type_str = headline["type"]
        proof = headline["proof"]
        line = str(headline["line"])
        kind = proof_kind(proof)
        pieces = split_arrows(type_str)
        conclusion = normalize_ws(pieces[-1]) if pieces else ""
        binder_text = headline["preamble"] + " " + type_str
        if conclusion == "True" or type_str == "True":
            vacuity.append("true_conclusion")
            fidelity = "trivialised"
        if any(normalize_ws(part) == "False" for part in pieces[:-1]):
            vacuity.append("false_hypothesis")
            fidelity = fidelity or "trivialised"
        if FALSE_BINDER.search(binder_text):
            vacuity.append("false_hypothesis")
            fidelity = fidelity or "trivialised"
        if len(pieces) >= 2 and any(normalize_ws(part) == conclusion and conclusion for part in pieces[:-1]):
            vacuity.append("assumes_conclusion")
            fidelity = fidelity or "trivialised"
        if EMPTY_BINDER.search(binder_text):
            vacuity.append("empty_type")
            fidelity = fidelity or "trivialised"
        if kind == "trivial":
            vacuity.append("trivial_proof")
            fidelity = "trivialised"
        elif kind == "true_intro":
            vacuity.append("true_intro")
            fidelity = "trivialised"
        elif kind == "decide":
            vacuity.append("numeric_decide")
            fidelity = fidelity or "special case"
        if SINF_RE.search(proof):
            vacuity.append("sinf_empty_headline")
        headline_line = normalize_ws(f"theorem {name} : {type_str}")[:220]
    else:
        headline_line = ""
        vacuity.append("no_headline")
    body = stripped
    if headline and proof:
        body = stripped.replace(proof, " ", 1)
    norm_claim = normalize_for_dup(f"{type_str} || {proof}")
    return {
        "tokens": tokens,
        "vacuity": vacuity,
        "fidelity_hint": fidelity,
        "headline_name": name,
        "headline_type": type_str[:500],
        "headline_line": headline_line,
        "headline_line_no": line,
        "proof_kind": kind,
        "proof_hash": _sha(normalize_ws(proof)) if proof else "",
        "proof_len": len(normalize_ws(proof)),
        "norm_hash": _sha(norm_claim) if len(norm_claim) >= 200 else "",
        "norm_len": len(norm_claim),
        "body_hash": _sha(normalize_for_dup(body)) if len(body) >= 20000 else "",
        "body_len": len(body),
        "imports": IMPORT_RE.findall(text),
        "quotes": quotes[:4],
        "stripped_len": len(stripped),
    }


def _earliest(group: list[dict]) -> dict:
    return min(group, key=lambda rec: (rec.get("date") or "9999", rec["problem_id"]))


def _scan_field(rec: dict, name: str, default=0):
    if rec.get(name) not in (None, ""):
        return rec[name]
    return rec.get("scan", {}).get(name, default)


def assign_duplicates(records: list[dict]) -> None:
    """Set duplicate_of on later members of an exact-proof, shared-body, or normalized-claim cluster."""
    buckets = {
        "proof": defaultdict(list),
        "body": defaultdict(list),
        "norm": defaultdict(list),
    }
    for rec in records:
        if _scan_field(rec, "proof_hash", "") and _scan_field(rec, "proof_len", 0) >= 80:
            buckets["proof"][_scan_field(rec, "proof_hash", "")].append(rec)
        if _scan_field(rec, "body_hash", "") and _scan_field(rec, "body_len", 0) >= 20000:
            buckets["body"][_scan_field(rec, "body_hash", "")].append(rec)
        if _scan_field(rec, "norm_hash", "") and _scan_field(rec, "norm_len", 0) >= 200:
            buckets["norm"][_scan_field(rec, "norm_hash", "")].append(rec)
    clusters = []
    for kind, groups in buckets.items():
        for key, group in groups.items():
            keys = {rec.get("lean_path") or rec["problem_id"] for rec in group}
            if len(keys) < 2:
                continue
            first = _earliest(group)
            ids = sorted({rec["problem_id"] for rec in group})
            clusters.append(
                {
                    "kind": kind,
                    "size": len(keys),
                    "earliest": first["problem_id"],
                    "earliest_path": first.get("lean_path") or "",
                    "members": ids[:12],
                    "bytes": max(_scan_field(rec, "body_len", 0) for rec in group),
                }
            )
            for rec in group:
                if (rec.get("lean_path") or rec["problem_id"]) == (first.get("lean_path") or first["problem_id"]):
                    continue
                if rec.get("duplicate_of"):
                    continue
                rec["duplicate_of"] = first["problem_id"]
                rec["duplicate_kind"] = kind
    assign_duplicates.clusters = clusters  # type: ignore[attr-defined]


def verdict_of(rec: dict) -> tuple[str, str, str]:
    """Return verdict, fidelity, evidence. Kernel fields are left to the typecheck merge."""
    if rec.get("file_status") != "ok":
        return "inconclusive", "not_checked", rec.get("file_note") or "Lean file was not in the pinned clone"
    scan = rec["scan"]
    tokens = set(scan["tokens"])
    vacuity = list(scan["vacuity"])
    fidelity = scan["fidelity_hint"] or "not_checked"
    evidence_bits = []
    if scan["headline_line"]:
        evidence_bits.append(scan["headline_line"])
    evidence_bits.extend(scan["quotes"][:2])
    fail = bool(tokens & FAIL_TOKENS) or bool(set(vacuity) & FAIL_VACUITY)
    if "numeric_decide" in vacuity:
        fail = True
        fidelity = "special case"
    if "no_headline" in vacuity and rec.get("claim_type", "").startswith("Full solution"):
        fail = True
        evidence_bits.append("no theorem solution, disproof, or main")
    if rec.get("duplicate_of"):
        fail = True
        evidence_bits.append(
            f"duplicate_kind={rec.get('duplicate_kind')} duplicate_of={rec['duplicate_of']}"
        )
    if rec.get("stmt_trivial"):
        fail = True
        fidelity = "trivialised"
        evidence_bits.append(rec.get("stmt_note") or "statement main is trivial")
    verdict = "fails" if fail else "inconclusive"
    if not fail and rec.get("built") is True and not (set(vacuity) - {"sinf_empty"}):
        # A kernel accept with no static defect still needs a fidelity pass
        # before it is called a surviving claim. The merge step sets that.
        verdict = "inconclusive"
    evidence = " | ".join(bit for bit in evidence_bits if bit)
    evidence = evidence.replace("\n", " ")[:500]
    vacuity_field = ",".join(dict.fromkeys(vacuity)) if vacuity else ""
    rec["vacuity_field"] = vacuity_field
    rec["sorry_field"] = "yes" if "sorry" in tokens or "admit" in tokens else "no"
    return verdict, fidelity, evidence


def load_targets(path: Path) -> list[dict]:
    with path.open() as handle:
        return list(csv.DictReader(handle))


def attach_files(rows: list[dict], directory: Path) -> list[dict]:
    records = []
    for index, row in enumerate(rows):
        dest = directory / f"{index:04d}.lean"
        meta = directory / f"{index:04d}.meta"
        note = ""
        used_sha = row.get("merge_commit_sha") or ""
        status = "missing"
        if meta.exists():
            parts = meta.read_text().split("\t")
            status = "ok" if parts and parts[0] == "ok" and dest.exists() and dest.stat().st_size > 0 else "missing"
            if len(parts) > 1 and parts[1]:
                used_sha = parts[1]
            if len(parts) > 3:
                note = parts[3]
        text = dest.read_text(errors="replace") if status == "ok" else ""
        scan = scan_source(text) if text else {}
        records.append(
            {
                "problem_id": row["problem_id"],
                "front": row["front"],
                "lean_path": row.get("lean_path") or "",
                "sha": used_sha if used_sha != "HEAD" else row.get("merge_commit_sha") or "HEAD",
                "date": row.get("merge_commit_date_utc") or "",
                "points": int(row.get("points") or 0),
                "lts_outcome": row.get("lts_outcome") or "",
                "claim_type": row.get("claim_type") or "",
                "erdos_status": row.get("erdosproblems_status") or "",
                "title": row.get("title") or "",
                "pr_url": row.get("pr_url") or "",
                "agent": row.get("agent") or "",
                "file_status": status,
                "file_note": note,
                "scan": scan,
                "text_path": str(dest) if status == "ok" else "",
            }
        )
    return records


def write_findings(records: list[dict], dest: Path) -> None:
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
        for rec in records:
            verdict, fidelity, evidence = verdict_of(rec)
            writer.writerow(
                {
                    "problem_id": rec["problem_id"],
                    "front": rec["front"],
                    "lean_path": rec["lean_path"],
                    "sha": rec["sha"],
                    "builds": rec.get("builds") or "not_run",
                    "axioms": rec.get("axioms") or ("custom" if "axiom" in set(rec["scan"].get("tokens") or []) else ""),
                    "sorry": rec.get("sorry_field") or "unknown",
                    "vacuity": rec.get("vacuity_field") or "",
                    "fidelity": rec.get("fidelity_override") or fidelity,
                    "duplicate_of": rec.get("duplicate_of") or "",
                    "verdict": rec.get("verdict_override") or verdict,
                    "evidence": rec.get("evidence_override") or evidence,
                }
            )


def apply_statements(records: list[dict], directory: Path) -> None:
    """If the imported statement's main type is True or trivial, the proof file fails with it."""
    if not directory.exists():
        return
    cache: dict[str, dict] = {}
    for rec in records:
        scan = rec.get("scan") or {}
        mods = [item.split(".", 1)[1] for item in scan.get("imports") or [] if item.startswith("OMAStatements.")]
        if not mods:
            continue
        mod = mods[0]
        if mod not in cache:
            path = directory / f"{mod}.lean"
            if not path.exists() or path.stat().st_size == 0:
                cache[mod] = {}
            else:
                cache[mod] = scan_source(path.read_text(errors="replace"))
        stmt = cache[mod]
        if not stmt:
            continue
        rec["stmt_type"] = stmt.get("headline_type") or ""
        vac = set(stmt.get("vacuity") or [])
        if vac & {"true_conclusion", "trivial_proof", "false_hypothesis", "assumes_conclusion", "empty_type"}:
            rec["stmt_trivial"] = True
            rec["stmt_note"] = f"statement {mod}: {stmt.get('headline_line') or ','.join(sorted(vac))}"[:240]


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(prog="humanlean.faddat_audit")
    parser.add_argument("--csv", required=True)
    parser.add_argument("--files", required=True)
    parser.add_argument("--statements", default="")
    parser.add_argument("--out", required=True)
    parser.add_argument("--summary", required=True)
    args = parser.parse_args(argv)
    records = attach_files(load_targets(Path(args.csv)), Path(args.files))
    if args.statements:
        apply_statements(records, Path(args.statements))
    assign_duplicates(records)
    out = Path(args.out)
    write_findings(records, out)
    summary = summarise(records)
    Path(args.summary).write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps({k: summary[k] for k in ("rows", "verdicts", "points", "tokens", "missing")}, indent=2))
    return 0


def summarise(records: list[dict]) -> dict:
    from collections import Counter

    verdicts = Counter()
    fronts = defaultdict(lambda: Counter())
    tokens = Counter()
    vac = Counter()
    points = Counter()
    for rec in records:
        verdict, _, _ = verdict_of(rec)
        verdict = rec.get("verdict_override") or verdict
        verdicts[verdict] += 1
        fronts[rec["front"]][verdict] += 1
        fronts[rec["front"]]["n"] += 1
        fronts[rec["front"]]["points"] += rec["points"]
        points[verdict] += rec["points"]
        for token in rec["scan"].get("tokens") or []:
            tokens[token] += 1
        for flag in (rec.get("vacuity_field") or "").split(","):
            if flag:
                vac[flag] += 1
    return {
        "rows": len(records),
        "verdicts": dict(verdicts),
        "points": dict(points),
        "tokens": dict(tokens),
        "vacuity": dict(vac),
        "fronts": {key: dict(value) for key, value in fronts.items()},
        "clusters": getattr(assign_duplicates, "clusters", []),
        "missing": sum(1 for rec in records if rec["file_status"] != "ok"),
    }


if __name__ == "__main__":
    raise SystemExit(main())
