"""Seventh kernel: Kim Morrison's Overfull, a Lean kernel checker written in plain TeX.

Overfull (https://github.com/kim-em/overfull) reads a lean4export NDJSON file and
prints ACCEPT, REJECT <reason>, or DECLINE <reason>. It is roughly lean4lean
re-expressed as TeX macros, so it shares no code with the C++ kernel, with
`leanchecker`, or with nanoda. That is the point of running it.

The repository has no licence file. HumanLean therefore never copies or
redistributes it: this module clones it at a pinned commit into a local cache
at check time and runs it from there.

The check is optional. If `tex` is not on PATH it reports `skipped` and the
gate does not fail. When `tex` is present, every target must be ACCEPTed and
the tampered control must be REJECTed.

Scope. Overfull is slow (TeX), so only declarations with a small export are
targets. Each target is exported with `lake env leanexport <module> -- <decl>`,
which emits the declaration and its whole dependency closure, and Overfull
re-checks that closure. Targets and measured sizes are in `OVERFULL_TARGETS`.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

from .util import ROOT

OVERFULL_REPO = "https://github.com/kim-em/overfull.git"
OVERFULL_COMMIT = "b275736e035f6128f2237b22aab21e411f55be97"

# (module, declaration, timeout seconds). Measured on the box on 2026-12-08:
# at_bound 368 export lines, ACCEPT in 18 s; two_plus_two 2,248 lines, ACCEPT in 183 s.
# double_add is 73,466 lines and did not finish in 900 s, so it is not a default target.
OVERFULL_TARGETS = [
    ("PalomarSolution", "HumanLean.Challenge.at_bound", 300),
    ("PalomarSolution", "HumanLean.Challenge.two_plus_two", 900),
]
# pigeon: 8,004 export lines, ACCEPT in 898 s on the box (2026-12-08).
# pigeon_fun: 11,403 export lines, not run to completion.
EXTENDED_TARGETS = [
    ("PalomarSolution", "HumanLean.Challenge.pigeon", 2400),
    ("PalomarSolution", "HumanLean.Challenge.pigeon_fun", 3600),
]


def _env() -> dict[str, str]:
    env = os.environ.copy()
    env["PATH"] = str(Path.home() / ".elan" / "bin") + os.pathsep + env.get("PATH", "")
    return env


def cache_dir() -> Path:
    base = os.environ.get("HUMANLEAN_CACHE") or str(Path.home() / ".cache" / "humanlean")
    return Path(base) / f"overfull-{OVERFULL_COMMIT[:12]}"


def fetch_overfull() -> Path:
    dest = cache_dir()
    if (dest / "check.py").is_file() and (dest / "kernel.tex").is_file():
        return dest
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    run = lambda *cmd: subprocess.run(cmd, cwd=dest, check=True, capture_output=True, text=True)
    run("git", "init", "-q")
    run("git", "remote", "add", "origin", OVERFULL_REPO)
    run("git", "fetch", "-q", "--depth", "1", "origin", OVERFULL_COMMIT)
    run("git", "checkout", "-q", "FETCH_HEAD")
    head = run("git", "rev-parse", "HEAD").stdout.strip()
    if head != OVERFULL_COMMIT:
        raise RuntimeError(f"overfull checkout is {head}, expected {OVERFULL_COMMIT}")
    return dest


def export_decl(root: Path, module: str, decl: str, out: Path) -> tuple[int, str]:
    with out.open("w") as fh:
        proc = subprocess.run(
            ["lake", "env", "leanexport", module, "--", decl],
            cwd=root, env=_env(), stdout=fh, stderr=subprocess.PIPE, text=True, timeout=600,
        )
    return proc.returncode, proc.stderr[-400:]


def run_overfull(checker: Path, ndjson: Path, timeout: int) -> dict:
    start = time.monotonic()
    try:
        proc = subprocess.run(
            ["python3", str(checker / "check.py"), str(ndjson)],
            capture_output=True, text=True, timeout=timeout,
        )
        code, out = proc.returncode, (proc.stdout.strip() or proc.stderr.strip()[-300:])
    except subprocess.TimeoutExpired:
        code, out = 124, f"timeout after {timeout} s"
    verdict = out.split()[0] if out else ""
    return {
        "exit": code,
        "verdict": verdict if verdict in {"ACCEPT", "REJECT", "DECLINE"} else "ERROR",
        "output": out[:300],
        "seconds": round(time.monotonic() - start, 1),
    }


def tamper(src: Path, dest: Path) -> bool:
    """Point the last theorem's value at the expression just before it.

    The export ends with the target theorem, whose value is the last expression.
    Replacing it with the previous expression gives a term of the wrong type,
    which a sound kernel must reject.
    """
    lines = src.read_text().splitlines()
    for i in range(len(lines) - 1, -1, -1):
        record = json.loads(lines[i])
        if "thm" in record:
            value = record["thm"]["value"]
            if value == 0:
                return False
            record["thm"]["value"] = value - 1
            lines[i] = json.dumps(record, separators=(",", ":"))
            dest.write_text("\n".join(lines) + "\n")
            return True
    return False


def overfull_report(root: Path = ROOT, extended: bool = False) -> dict:
    report: dict = {
        "kernel": "overfull",
        "repository": OVERFULL_REPO,
        "commit": OVERFULL_COMMIT,
        "license": "none published (all rights reserved by default); fetched at check time, not redistributed",
        "author": "Kim Morrison",
    }
    tex = shutil.which("tex")
    if not tex:
        report.update(status="skipped", reason="tex not on PATH; Overfull needs TeX Live")
        return report
    tex_ver = subprocess.run(["tex", "--version"], capture_output=True, text=True).stdout.splitlines()[:1]
    report["tex"] = tex_ver[0] if tex_ver else tex
    try:
        checker = fetch_overfull()
    except (OSError, subprocess.CalledProcessError, RuntimeError) as exc:
        report.update(status="skipped", reason=f"could not fetch overfull: {exc}")
        return report
    work = cache_dir().parent / "overfull-exports"
    work.mkdir(parents=True, exist_ok=True)
    targets = OVERFULL_TARGETS + (EXTENDED_TARGETS if extended else [])
    rows = []
    for module, decl, timeout in targets:
        out = work / f"{decl}.ndjson"
        code, err = export_decl(root, module, decl, out)
        row = {"module": module, "declaration": decl, "export_exit": code}
        if code != 0:
            row.update(verdict="ERROR", output=err)
        else:
            row["export_lines"] = sum(1 for _ in out.open())
            row.update(run_overfull(checker, out, timeout))
        rows.append(row)
    report["targets"] = rows
    # Tampered control on the smallest target.
    first = work / f"{targets[0][1]}.ndjson"
    bad = work / f"{targets[0][1]}.tampered.ndjson"
    control = {"declaration": targets[0][1], "mutation": "last theorem value -> previous expression id"}
    if first.exists() and tamper(first, bad):
        control.update(run_overfull(checker, bad, targets[0][2]))
    else:
        control.update(verdict="ERROR", output="could not build tampered control")
    report["tampered_control"] = control
    ok = all(r.get("verdict") == "ACCEPT" for r in rows) and control.get("verdict") == "REJECT"
    report["status"] = "verified" if ok else "failed"
    report["note"] = (
        "ACCEPT means Overfull re-typechecked the exported closure of each declaration. "
        "Overfull admits declared axioms; the axiom whitelist is a separate check."
    )
    return report
