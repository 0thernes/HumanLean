"""Claim id, Lean path, squash-merge commit, and LTS outcome.

LTS lands a proof by squash merge. The commit subject ends in `(#PR)` and
names the Lean file. Outcome follows lib/outcome.ts: a confirmed review of an
open problem is "open"; a flag is "misstated"; no review yet is "pending";
known and warmup stay what the catalogue says; anything else is a step.
"""

from __future__ import annotations

import csv
import json
import re
import subprocess
from pathlib import Path

SUBJECT_PR = re.compile(r"\(#(\d+)\)\s*$")
EXPLICIT_PATH = re.compile(
    r"(?:proofs|reductions|statements)/([A-Za-z0-9_.'-]+)\.lean"
)
CREATE_LEAN = re.compile(r"^Create ([A-Za-z0-9_.'-]+)\.lean$")
BARE_ID = re.compile(r"^[A-Za-z0-9_.'-]+$")
OF_ID = re.compile(r"(?:of|:)\s+([A-Za-z0-9_.'-]+?)(?:\.lean)?\s*$")
SETTLED_STATE = re.compile(r"^(proved|disproved|solved)\b")
TEXTBOOK_EASY = {"ComplexityTheory.coP_eq_P", "ComplexityTheory.P_subset_BPP"}
SKIP_FIRST = {"shorten", "proof", "receipt", "create", "update", "fix"}

REFERENCE = {
    "rows": 48593,
    "sha256": "29f0e5f565ead49813a087781ea6ed40687202102bd7efbe5a53f1c7210d2659",
    "with_merge_sha": 0.974,
    "with_lean_path": 0.996,
    "outcomes": {
        "step": 19038,
        "pending": 16133,
        "known": 8320,
        "open": 3093,
        "misstated": 1927,
        "warmup": 82,
    },
    "erdos": 12899,
    "noted_at": "2026-12-07T10:26:00Z",
}

COLUMNS = [
    "claim_id",
    "lean_path",
    "merge_commit_sha",
    "pr",
    "outcome",
    "review_verdict",
    "kind",
    "erdos",
    "source",
]


def ids_from_subject(subject: str) -> tuple[int | None, list[str]]:
    match = SUBJECT_PR.search(subject)
    if not match:
        return None, []
    pr = int(match.group(1))
    body = subject[: match.start()].strip()
    paths = EXPLICIT_PATH.findall(body)
    if paths:
        return pr, paths
    created = CREATE_LEAN.fullmatch(body)
    if created:
        return pr, [created.group(1)]
    if BARE_ID.fullmatch(body):
        return pr, [body]
    first = body.split()[0] if body else ""
    first_key = first.lower().rstrip(":")
    if BARE_ID.fullmatch(first) and first_key not in SKIP_FIRST:
        return pr, [first]
    named = OF_ID.search(body)
    if named:
        return pr, [named.group(1)]
    return pr, []


def _load_json(path: Path):
    if not path.exists():
        return None
    return json.loads(path.read_text())


def load_reviews(repo: Path) -> dict[str, str]:
    """id -> confirmed | misstated | known. Maintainer confirmation wins."""
    maintainer = _load_json(repo / "content" / "open_review.json") or {}
    community = _load_json(repo / "content" / "community_review.json") or {}
    flagged = {**(community.get("flagged") or {}), **(maintainer.get("flagged") or {})}
    known = {**(community.get("known") or {}), **(maintainer.get("known") or {})}
    confirmed = dict(maintainer.get("confirmed") or {})
    for claim_id in confirmed:
        flagged.pop(claim_id, None)
        known.pop(claim_id, None)
    verdict = {claim_id: "misstated" for claim_id in flagged}
    verdict.update({claim_id: "known" for claim_id in known})
    verdict.update({claim_id: "confirmed" for claim_id in confirmed})
    return verdict


def load_problems(repo: Path) -> dict[str, dict]:
    problems: dict[str, dict] = {}
    catalog = _load_json(repo / "data" / "catalog.json") or {}
    for problem in catalog.get("problems") or []:
        problems[problem["id"]] = problem
    extra = _load_json(repo / "data" / "extra.json") or {}
    for problem in extra.get("problems") or []:
        problems.setdefault(problem["id"], problem)
    statements = _load_json(repo / "data" / "statements.json") or {}
    if isinstance(statements, dict):
        for claim_id, body in statements.items():
            current = problems.get(claim_id)
            if current is None:
                problems[claim_id] = {
                    "id": claim_id,
                    "kind": "open",
                    "source": "formalized here",
                    "erdos": body.get("erdos") if isinstance(body, dict) else None,
                    "_synthetic": True,
                }
            elif current.get("kind") == "unformalized":
                current["kind"] = "open"
    return problems


def kind_of(claim_id: str, problem: dict | None, proved_here: bool) -> str | None:
    if problem is None:
        return None
    kind = problem.get("kind")
    if kind == "warmup" and problem.get("category") == "textbook" and claim_id not in TEXTBOOK_EASY:
        kind = "known"
    state = problem.get("erdosState") or ""
    variant = ".variants." in claim_id or ".variant." in claim_id
    if kind == "open" and SETTLED_STATE.match(state) and not variant and not proved_here:
        kind = "known"
    if problem.get("_synthetic"):
        return "open"
    return kind


def outcome_of(kind: str | None, verdict: str | None) -> str:
    if kind is None and verdict:
        kind = "open"
    if kind in {"open", "unformalized"}:
        if verdict == "confirmed":
            return "open"
        if verdict == "misstated":
            return "misstated"
        if verdict == "known":
            return "known"
        return "pending"
    if kind == "known":
        return "known"
    if kind == "warmup":
        return "warmup"
    return "step"


def _git_subjects(repo: Path) -> list[tuple[str, str]]:
    proc = subprocess.run(
        ["git", "log", "--format=%H%x09%s"],
        cwd=repo,
        text=True,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr[-400:] or "git log failed")
    rows = []
    for line in proc.stdout.splitlines():
        sha, sep, subject = line.partition("\t")
        if sep:
            rows.append((sha, subject))
    return rows


def lean_paths(repo: Path) -> dict[str, str]:
    found: dict[str, str] = {}
    for folder in ("proofs", "reductions", "statements"):
        directory = repo / folder
        if not directory.is_dir():
            continue
        for path in directory.glob("*.lean"):
            # proofs win over a same-stem reduction or statement
            found.setdefault(path.stem, f"{folder}/{path.name}")
    return found


def is_erdos(claim_id: str, problem: dict | None) -> bool:
    if problem and problem.get("erdos") not in (None, "", 0):
        return True
    source = (problem or {}).get("source") or ""
    if "Erdős" in source or source.startswith("Erdos"):
        return True
    lowered = claim_id.lower()
    return lowered.startswith("erdos") or ".erdos_" in lowered or lowered.startswith("erdos-")


def build_rows(repo: Path, history: Path | None = None) -> tuple[list[dict], dict]:
    history = history or repo
    subjects = _git_subjects(history)
    latest: dict[str, tuple[str, int]] = {}
    named_commits = 0
    for sha, subject in subjects:
        pr, ids = ids_from_subject(subject)
        if pr is None or not ids:
            continue
        named_commits += 1
        for claim_id in ids:
            if claim_id not in latest:
                latest[claim_id] = (sha, pr)
    paths = lean_paths(repo)
    problems = load_problems(repo)
    verdicts = load_reviews(repo)
    claim_ids = set(paths) | set(latest)
    rows = []
    for claim_id in claim_ids:
        sha, pr = latest.get(claim_id, ("", 0))
        path = paths.get(claim_id, "")
        problem = problems.get(claim_id)
        proved = bool(path.startswith("proofs/")) or (repo / "proofs" / f"{claim_id}.lean").exists()
        kind = kind_of(claim_id, problem, proved)
        verdict = verdicts.get(claim_id, "")
        outcome = outcome_of(kind, verdict or None)
        erdos_flag = is_erdos(claim_id, problem)
        rows.append(
            {
                "claim_id": claim_id,
                "lean_path": path,
                "merge_commit_sha": sha,
                "pr": pr or "",
                "outcome": outcome,
                "review_verdict": verdict,
                "kind": kind or "",
                "erdos": "yes" if erdos_flag else "",
                "source": (problem or {}).get("source") or "",
            }
        )
    rows.sort(key=lambda row: row["claim_id"])
    stats = summarize(rows, named_commits, len(subjects))
    return rows, stats


def summarize(rows: list[dict], named_commits: int, commits: int) -> dict:
    from collections import Counter

    outcomes = Counter(row["outcome"] for row in rows)
    with_sha = sum(1 for row in rows if row["merge_commit_sha"])
    with_path = sum(1 for row in rows if row["lean_path"])
    erdos = sum(1 for row in rows if row["erdos"] == "yes")
    total = len(rows) or 1
    return {
        "rows": len(rows),
        "commits_read": commits,
        "subjects_naming_a_file": named_commits,
        "with_merge_sha": with_sha,
        "with_merge_sha_pct": round(100 * with_sha / total, 2),
        "with_lean_path": with_path,
        "with_lean_path_pct": round(100 * with_path / total, 2),
        "outcomes": dict(outcomes),
        "erdos": erdos,
        "reference": REFERENCE,
    }


def write_map(repo: Path, dest: Path, history: Path | None = None) -> dict:
    rows, stats = build_rows(repo, history)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    (dest.with_name("claim_map_counts.json")).write_text(json.dumps(stats, indent=2) + "\n")
    return stats


def load_map(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))
