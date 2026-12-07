"""Typecheck LTS proof files with tools/check.sh, one merge commit at a time.

Priority:
  a  Erdős claims whose outcome is open (that is the confirmed review)
  b  outcome misstated
  c  vacuity-pattern files (trivial main, True.intro, sInf_empty)
  d  a seeded sample of the rest

A file is typechecked only when check.sh actually runs. The result is appended
to typecheck_results.jsonl so a later run continues.
"""

from __future__ import annotations

import json
import os
import random
import re
import subprocess
import threading
import time
from pathlib import Path

from .claimmap import load_map

AXIOM_RE = re.compile(
    r"'([^']+)'\s*(depends on axioms:\s*\[[^\]]*\]|does not depend on any axioms)"
)
SAMPLE_SEED = 20261207


def _elan_path() -> str:
    return str(Path.home() / ".elan" / "bin") + os.pathsep + os.environ.get("PATH", "")


def bucket_of(row: dict, vacuity: set[str]) -> str | None:
    path = row.get("lean_path") or ""
    if not path.startswith("proofs/"):
        return None
    erdos = row.get("erdos") == "yes" or "erdos" in row.get("claim_id", "").lower()
    outcome = row.get("outcome") or ""
    verdict = row.get("review_verdict") or ""
    if erdos and (outcome == "open" or verdict == "confirmed"):
        return "a"
    if outcome == "misstated":
        return "b"
    if path in vacuity or row.get("claim_id") in vacuity:
        return "c"
    return "d"


def vacuity_paths(repo: Path) -> set[str]:
    """Files matching the v1 patterns, found with ripgrep rather than a full parse."""
    patterns = (
        "sInf_empty",
        r"theorem\s+OMA\.solution\b[^\n]*:=\s*by\s+trivial\b",
        r"theorem\s+OMA\.solution\b[^\n]*:=\s*by\s*\n\s*intro[^\n]*\n\s*exact\s+trivial\b",
        r"theorem OMA\.solution[\s\S]{0,240}True\.intro",
    )
    found: set[str] = set()
    for pattern in patterns:
        proc = subprocess.run(
            ["rg", "-l", "-U", "--glob", "*.lean", pattern, "proofs", "reductions"],
            cwd=repo,
            text=True,
            capture_output=True,
            check=False,
        )
        for line in proc.stdout.splitlines():
            if line.startswith("proofs/") or line.startswith("reductions/"):
                found.add(line)
    return found


def _blob(repo: Path, spec: str) -> str:
    proc = subprocess.run(
        ["git", "rev-parse", spec],
        cwd=repo,
        text=True,
        capture_output=True,
        check=False,
    )
    return proc.stdout.strip() if proc.returncode == 0 else ""


def materialize(row: dict, dest: Path, work: Path, history: Path) -> str:
    """Write the file as of its merge commit. Return a note if HEAD was used."""
    rel = row["lean_path"]
    dest.parent.mkdir(parents=True, exist_ok=True)
    sha = row.get("merge_commit_sha") or ""
    if not sha:
        source = work / rel
        if not source.exists():
            raise FileNotFoundError(rel)
        dest.write_bytes(source.read_bytes())
        return "no (#PR) subject; checked the bytes at the audit HEAD"
    head_blob = _blob(work, f"HEAD:{rel}")
    merge_blob = _blob(history, f"{sha}:{rel}")
    if head_blob and merge_blob and head_blob == merge_blob:
        dest.write_bytes((work / rel).read_bytes())
        return ""
    proc = subprocess.run(
        ["git", "show", f"{sha}:{rel}"],
        cwd=history,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0 or not proc.stdout:
        source = work / rel
        if source.exists():
            dest.write_bytes(source.read_bytes())
            return "merge blob unavailable; checked the bytes at the audit HEAD"
        raise FileNotFoundError(proc.stderr.decode()[-200:])
    dest.write_bytes(proc.stdout)
    return ""


def parse_axioms(log: str) -> str:
    found = []
    for name, clause in AXIOM_RE.findall(log or ""):
        if "does not depend" in clause:
            found.append(f"{name}: []")
        else:
            found.append(f"{name}: {clause.split('[', 1)[-1].rstrip(']')}")
    return "; ".join(found)


def check_one(row: dict, worker: int, work: Path, history: Path, fc_root: Path) -> dict:
    root = Path(f"/tmp/tcw/{worker}")
    root.mkdir(parents=True, exist_ok=True)
    for name in ("tools", "data", "statements", "reductions", "content"):
        link = root / name
        target = work / name
        if not link.exists() and target.exists():
            link.symlink_to(target)
    rel = row["lean_path"]
    dest = root / rel
    note = ""
    try:
        note = materialize(row, dest, work, history)
    except (OSError, FileNotFoundError) as exc:
        return {
            **_base(row),
            "bucket": row.get("_bucket") or "",
            "built": False,
            "typechecked": False,
            "axioms": "",
            "elapsed_s": 0,
            "error": str(exc)[:500],
            "verdict": "",
            "note": "could not materialize the merge blob",
        }
    verdict_path = Path(f"/tmp/oma-verdicts/{worker}-{os.getpid()}.json")
    verdict_path.parent.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["PATH"] = _elan_path()
    env["OMA_FC"] = str(fc_root)
    started = time.time()
    try:
        proc = subprocess.run(
            ["bash", "tools/check.sh", rel, str(verdict_path)],
            cwd=root,
            env=env,
            text=True,
            capture_output=True,
            timeout=1500,
            check=False,
        )
        elapsed = round(time.time() - started, 2)
        tail = (proc.stderr or "")[-500:]
    except subprocess.TimeoutExpired as exc:
        elapsed = round(time.time() - started, 2)
        return {
            **_base(row),
            "bucket": row["_bucket"],
            "built": False,
            "typechecked": True,
            "axioms": "",
            "elapsed_s": elapsed,
            "error": f"timeout after {elapsed}s",
            "verdict": "timeout",
            "note": note,
        }
    verdict = ""
    reason = ""
    log = ""
    if verdict_path.exists():
        try:
            payload = json.loads(verdict_path.read_text())
            verdict = payload.get("verdict") or ""
            reason = payload.get("reason") or ""
            log = payload.get("log") or ""
        except json.JSONDecodeError:
            reason = "verdict json did not parse"
    axioms = parse_axioms(log)
    built = verdict == "accepted"
    error = "" if built else (reason or tail or f"exit {proc.returncode}")
    return {
        **_base(row),
        "bucket": row["_bucket"],
        "built": built,
        "typechecked": True,
        "axioms": axioms,
        "elapsed_s": elapsed,
        "error": error[:500],
        "verdict": verdict,
        "note": note,
    }


def _base(row: dict) -> dict:
    return {
        "claim_id": row.get("claim_id") or "",
        "lean_path": row.get("lean_path") or "",
        "merge_commit_sha": row.get("merge_commit_sha") or "",
    }


def load_results(path: Path) -> dict[str, dict]:
    found = {}
    if not path.exists():
        return found
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("lean_path"):
            found[row["lean_path"]] = row
    return found


def select_queue(rows: list[dict], vacuity: set[str], sample: int, done: set[str]) -> list[dict]:
    grouped: dict[str, list[dict]] = {"a": [], "b": [], "c": [], "d": []}
    for row in rows:
        bucket = bucket_of(row, vacuity)
        if bucket is None:
            continue
        if row["lean_path"] in done:
            continue
        row = dict(row)
        row["_bucket"] = bucket
        grouped[bucket].append(row)
    pin = {"proofs/erdos-708.lean"}
    grouped["b"].sort(key=lambda row: (0 if row["lean_path"] in pin else 1, row["claim_id"]))
    grouped["d"].sort(key=lambda row: row["claim_id"])
    rng = random.Random(SAMPLE_SEED)
    picked = grouped["d"][:]
    rng.shuffle(picked)
    grouped["d"] = picked[:sample]
    # Vacuity files are checked after the Erdős open set and before the long
    # misstated queue, so those v1 hits get a build in this run.
    return grouped["a"] + grouped["c"] + grouped["b"] + grouped["d"]


def run_typecheck(
    map_path: Path,
    repo: Path,
    history: Path,
    results_path: Path,
    workers: int = 4,
    sample: int = 40,
    fc_root: Path = Path("/tmp/fcw"),
) -> dict:
    rows = load_map(map_path)
    vacuity = vacuity_paths(repo)
    done = set(load_results(results_path))
    queue = select_queue(rows, vacuity, sample, done)
    results_path.parent.mkdir(parents=True, exist_ok=True)
    lock = threading.Lock()
    counts = {"a": {"attempted": 0, "built": 0, "failed": 0}, "b": {}, "c": {}, "d": {}}
    for key in counts:
        counts[key] = {"attempted": 0, "built": 0, "failed": 0}

    def append(result: dict) -> None:
        with lock:
            with results_path.open("a") as handle:
                handle.write(json.dumps(result) + "\n")
            bucket = result.get("bucket") or "d"
            slot = counts.setdefault(bucket, {"attempted": 0, "built": 0, "failed": 0})
            if result.get("typechecked"):
                slot["attempted"] += 1
                if result.get("built"):
                    slot["built"] += 1
                else:
                    slot["failed"] += 1

    import queue as queue_mod
    from concurrent.futures import ThreadPoolExecutor, as_completed

    slots: queue_mod.Queue[int] = queue_mod.Queue()
    for worker in range(1, workers + 1):
        slots.put(worker)

    def task(row: dict) -> dict:
        worker = slots.get()
        try:
            fc = fc_root / str(worker) / "fc"
            try:
                return check_one(row, worker, repo, history, fc)
            except Exception as exc:  # one bad file should not stop the queue
                return {
                    **_base(row),
                    "bucket": row.get("_bucket") or "",
                    "built": False,
                    "typechecked": False,
                    "axioms": "",
                    "elapsed_s": 0,
                    "error": f"{type(exc).__name__}: {exc}"[:500],
                    "verdict": "",
                    "note": "",
                }
        finally:
            slots.put(worker)

    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(task, row) for row in queue]
        for future in as_completed(futures):
            result = future.result()
            append(result)
            print(
                result.get("bucket"),
                "built" if result.get("built") else "fail",
                result.get("elapsed_s"),
                result.get("lean_path"),
                flush=True,
            )
    write_results_csv(results_path)
    return {"queued": len(queue), "this_run": counts, "vacuity_files": len(vacuity)}


def write_results_csv(results_path: Path) -> None:
    import csv
    rows = list(load_results(results_path).values())
    dest = results_path.with_suffix(".csv")
    fields = ["claim_id", "lean_path", "merge_commit_sha", "bucket", "built", "typechecked", "axioms", "elapsed_s", "verdict", "error", "note"]
    with dest.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
