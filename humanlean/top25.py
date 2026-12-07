"""Typecheck the top-25 claimant list.

Priority: every row that is not OEIS or not marked routine, then a seeded
sample so each claimant has at least 20 checked rows, or all of them if they
have fewer. Seed 20261207. Claimants are shuffled in alphabetical order.
"""

from __future__ import annotations

import csv
import random
import re
from collections import defaultdict
from pathlib import Path

from .audit import SINF_EMPTY, TRIVIAL_MAIN, scan_text
from .typecheck_lts import check_one
from .util import strip_lean_comments

SEED = 20261207
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
BANNED = {"sorryAx", "Lean.ofReduceBool"}
WEAK = re.compile(
    r"special case|weakened|only the case|finite verification|we only prove",
    re.I,
)
TRUE_DEF = re.compile(r":\s*Prop\s*:=\s*True\b")
FALSE_HYP = re.compile(r"\(\s*\w+\s*:\s*False\s*\)|:\s*False\s*→")

RESULT_FIELDS = [
    "claimant",
    "problem_id",
    "lean_path",
    "sha",
    "builds",
    "axioms",
    "sorry",
    "vacuity",
    "fidelity",
    "verdict",
    "note",
]


def _oeis(row: dict) -> bool:
    if row.get("front") == "OEIS":
        return True
    pid = row.get("problem_id", "").lower()
    path = row.get("lean_path", "").lower()
    return pid.startswith("oeis") or "/oeis-" in path or path.startswith("proofs/oeis-")


def _routine(row: dict) -> bool:
    return row.get("review_routine", "").strip().lower() == "true"


def _priority(row: dict) -> bool:
    return (not _oeis(row)) or (not _routine(row))


def select_rows(rows: list[dict], seed: int = SEED) -> list[dict]:
    """Non-OEIS and non-routine rows first, then a per-user fill to 20."""
    by: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        by[row["claimant"]].append(row)
    rng = random.Random(seed)
    chosen: list[dict] = []
    fills: list[dict] = []
    for claimant in sorted(by):
        group = by[claimant]
        pri = [row for row in group if _priority(row)]
        rest = [row for row in group if not _priority(row)]
        if len(group) <= 20:
            take = list(group)
            extra = [row for row in take if row not in pri]
        else:
            take = list(pri)
            need = 20 - len(take)
            extra = []
            if need > 0:
                pool = sorted(rest, key=lambda row: row["problem_id"])
                rng.shuffle(pool)
                extra = pool[:need]
                take.extend(extra)
        for row in pri:
            item = dict(row)
            item["_why"] = "priority"
            chosen.append(item)
        for row in extra:
            item = dict(row)
            item["_why"] = "sample"
            fills.append(item)
    chosen.sort(key=lambda row: (0 if not _oeis(row) else 1, row["claimant"], row["problem_id"]))
    fills.sort(key=lambda row: (row["claimant"], row["problem_id"]))
    return chosen + fills


def _axioms_bad(axioms: str) -> list[str]:
    bad = []
    if not axioms:
        return []
    for part in axioms.split(";"):
        _, _, rest = part.partition(":")
        inner = rest.strip().strip("[]")
        for name in [piece.strip() for piece in inner.split(",") if piece.strip()]:
            if name not in ALLOWED or name in BANNED:
                bad.append(name)
    return bad


def _static(text: str) -> tuple[str, str]:
    stripped = strip_lean_comments(text)
    hits = [hit["rule"] for hit in scan_text(text) if hit["rule"] in {"sorry", "admit", "native_decide", "axiom", "implemented_by", "extern"}]
    vacuity = []
    if TRIVIAL_MAIN.search(stripped):
        vacuity.append("trivial-main")
    if SINF_EMPTY.search(stripped):
        vacuity.append("sInf_empty")
    if TRUE_DEF.search(stripped):
        vacuity.append("Prop:=True")
    if FALSE_HYP.search(stripped):
        vacuity.append("False-hypothesis")
    if "native_decide" in hits or "native_decide" in stripped:
        vacuity.append("native_decide")
    if "Lean.ofReduceBool" in stripped:
        vacuity.append("Lean.ofReduceBool")
    sorry = "yes" if "sorry" in hits or "admit" in hits else "no"
    return sorry, ";".join(vacuity) if vacuity else "no"


def _statement_text(repo: Path, history: Path, row: dict) -> str:
    stem = Path(row["lean_path"]).stem
    rel = f"statements/{stem}.lean"
    sha = row.get("merge_commit_sha") or ""
    if sha:
        import subprocess
        proc = subprocess.run(
            ["git", "show", f"{sha}:{rel}"],
            cwd=history,
            capture_output=True,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout:
            return proc.stdout.decode("utf-8", "replace")
    path = repo / rel
    if path.exists():
        return path.read_text(errors="replace")
    return ""


def _fidelity(row: dict, statement: str, proof: str) -> tuple[str, str]:
    flags = []
    pid = row.get("problem_id") or ""
    if ".variants" in pid or ".parts" in pid:
        flags.append("specialised")
    if not statement:
        return ("unchecked" if not flags else ";".join(flags)), "no statement file at the merge commit"
    raw = statement
    stripped = strip_lean_comments(statement)
    if TRUE_DEF.search(stripped) or TRUE_DEF.search(strip_lean_comments(proof)):
        flags.append("trivialised")
    if WEAK.search(raw):
        flags.append("weakened")
    if TRIVIAL_MAIN.search(strip_lean_comments(proof)):
        if "trivialised" not in flags:
            flags.append("trivialised")
    if not flags:
        return "ok", ""
    return ";".join(dict.fromkeys(flags)), "statement/proof text matched a fidelity pattern"


def _verdict(builds: str, axioms: str, sorry: str, vacuity: str, fidelity: str, ran: bool) -> str:
    if not ran:
        return "inconclusive"
    if builds == "no" and "exit 137" not in axioms and "killed" not in axioms:
        return "fails"
    bad = _axioms_bad(axioms) if builds == "yes" else []
    if bad or sorry == "yes" or (vacuity not in {"", "no"}):
        return "fails"
    if any(flag in fidelity for flag in ("trivialised", "specialised", "weakened")):
        return "fails"
    if builds != "yes" or fidelity == "unchecked":
        return "inconclusive"
    return "survives"


def judge_row(row: dict, worker: int, repo: Path, history: Path, fc_root: Path) -> dict:
    checked = check_one(
        {
            "claim_id": row["problem_id"],
            "lean_path": row["lean_path"],
            "merge_commit_sha": row["merge_commit_sha"],
            "_bucket": row.get("_why") or "",
        },
        worker,
        repo,
        history,
        fc_root / str(worker) / "fc",
    )
    proof_path = Path(f"/tmp/tcw/{worker}") / row["lean_path"]
    proof = proof_path.read_text(errors="replace") if proof_path.exists() else ""
    sorry, vacuity = _static(proof) if proof else ("", "")
    statement = _statement_text(repo, history, row)
    fidelity, fidelity_note = _fidelity(row, statement, proof)
    ran = bool(checked.get("typechecked"))
    builds = "yes" if checked.get("built") else ("no" if ran else "no")
    if not ran:
        builds = "no"
    axioms = checked.get("axioms") or ""
    error = checked.get("error") or ""
    if not ran or (not checked.get("built") and "137" in error):
        # keep the kernel message in axioms only when we have a real print
        pass
    if _axioms_bad(axioms):
        vacuity = vacuity if vacuity != "no" else "no"
    verdict = _verdict(builds, axioms if checked.get("built") else error, sorry or "no", vacuity or "no", fidelity, ran)
    if ran and not checked.get("built") and ("137" in error or "killed" in error or "timeout" in error):
        verdict = "inconclusive"
        builds = "no"
    note_parts = [part for part in (checked.get("note"), error, fidelity_note, row.get("_why")) if part]
    return {
        "claimant": row["claimant"],
        "problem_id": row["problem_id"],
        "lean_path": row["lean_path"],
        "sha": row["merge_commit_sha"],
        "builds": builds if ran else "no",
        "axioms": axioms if checked.get("built") else (error[:240] if error else ""),
        "sorry": sorry or "no",
        "vacuity": vacuity or "no",
        "fidelity": fidelity,
        "verdict": verdict,
        "note": " | ".join(note_parts)[:500],
    }


def write_results(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=RESULT_FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def scorecard(rows: list[dict]) -> str:
    by: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        by[row["claimant"]].append(row)
    lines = [
        "# Top-25 claimant scorecard",
        "",
        "Pacific date 2026-12-07. Seed `20261207`. A row survives only when `tools/check.sh` accepted it, the printed axioms are among `propext`, `Classical.choice`, and `Quot.sound`, and the static scan did not flag sorry, vacuity, or a weakened, specialised, or trivialised statement. This is not a claim that the mathematics is proved.",
        "",
        "| claimant | checked | builds | clean axioms | fidelity issues | survive rate | verdict |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for claimant in sorted(by):
        group = by[claimant]
        checked = len(group)
        builds = sum(1 for row in group if row["builds"] == "yes")
        clean = sum(1 for row in group if row["builds"] == "yes" and not _axioms_bad(row["axioms"]))
        fidelity = sum(1 for row in group if any(flag in row["fidelity"] for flag in ("trivialised", "specialised", "weakened")))
        survives = sum(1 for row in group if row["verdict"] == "survives")
        fails = sum(1 for row in group if row["verdict"] == "fails")
        rate = f"{survives}/{checked}"
        if fails:
            final = "fails"
        elif survives == checked and checked:
            final = "survives"
        else:
            final = "inconclusive"
        lines.append(
            f"| {claimant} | {checked} | {builds} | {clean} | {fidelity} | {rate} | {final} |"
        )
    lines.append("")
    return "\n".join(lines)


def run(source: Path, repo: Path, history: Path, out_csv: Path, out_md: Path, workers: int = 6) -> list[dict]:
    import queue as queue_mod
    import threading
    from concurrent.futures import ThreadPoolExecutor

    rows = list(csv.DictReader(source.open()))
    queue_rows = select_rows(rows)
    done = {}
    if out_csv.exists():
        for row in csv.DictReader(out_csv.open()):
            done[row["lean_path"]] = row
    pending = [row for row in queue_rows if row["lean_path"] not in done]
    fc_root = Path("/tmp/fcw")
    lock = threading.Lock()
    results = list(done.values())

    def save() -> None:
        ordered = sorted(results, key=lambda row: (row["claimant"], row["problem_id"]))
        write_results(out_csv, ordered)
        out_md.write_text(scorecard(ordered))

    slots: queue_mod.Queue[int] = queue_mod.Queue()
    for worker in range(1, workers + 1):
        slots.put(worker)

    def task(row: dict) -> dict:
        worker = slots.get()
        try:
            return judge_row(row, worker, repo, history, fc_root)
        except Exception as exc:
            return {
                "claimant": row["claimant"],
                "problem_id": row["problem_id"],
                "lean_path": row["lean_path"],
                "sha": row["merge_commit_sha"],
                "builds": "no",
                "axioms": "",
                "sorry": "",
                "vacuity": "",
                "fidelity": "",
                "verdict": "inconclusive",
                "note": f"{type(exc).__name__}: {exc}"[:400],
            }
        finally:
            slots.put(worker)

    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(task, row) for row in pending]
        for index, future in enumerate(futures):
            # completion order is fine; save as they finish via as_completed
            pass
        from concurrent.futures import as_completed
        for future in as_completed(futures):
            result = future.result()
            with lock:
                results.append(result)
                save()
            print(result["verdict"], result["claimant"], result["problem_id"], flush=True)
    save()
    return results
