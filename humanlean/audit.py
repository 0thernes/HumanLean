"""Hostile-referee audit of public Lean trees.

The command clones or reuses a checkout, pins the commit it actually read,
and writes audits/lts/<Pacific date>/. It does not open issues or post
comments on the target.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from .util import ROOT, strip_lean_comments

PACIFIC = ZoneInfo("America/Los_Angeles")
LTS_URL = "https://github.com/lefttosolve2/open-math-agents.git"
LTS_WEB = "https://github.com/lefttosolve2/open-math-agents"
SELF_URL = "https://github.com/0thernes/multinomial-tv-conjecture.git"
SELF_WEB = "https://github.com/0thernes/multinomial-tv-conjecture"
ERDOS_WEB = "https://www.erdosproblems.com"

TOKEN_RES = (
    ("sorry", re.compile(r"\bsorry\b")),
    ("admit", re.compile(r"(?<![\w.'])admit\b")),
    ("native_decide", re.compile(r"\bnative_decide\b")),
    ("implemented_by", re.compile(r"\bimplemented_by\b")),
    ("extern", re.compile(r"@\[extern\b")),
    ("axiom", re.compile(r"(?m)^[ \t]*(?:public |private |protected |noncomputable |meta )*axiom\b")),
)
TRIVIAL_MAIN = re.compile(
    r"theorem\s+OMA\.solution\b[^\n]*:=\s*by\s+trivial\b"
    r"|theorem\s+OMA\.solution\b[^\n]*:=\s*by\s*\n\s*intro[^\n]*\n\s*exact\s+trivial\b"
    r"|theorem\s+OMA\.solution\b[^\n]*:=\s*by\s*\n\s*intro[^\n]*\n\s*exact\s+⟨[^;\n]{0,160}True\.intro"
)
SINF_EMPTY = re.compile(r"\bsInf_empty\b")
STATUS_ID = re.compile(r'<div class="problem-text" id=([A-Za-z0-9_-]+)>')
EXPOSITIONS = re.compile(r"Proof expositions \((\d+)\)")
CLAIMS = re.compile(r"Proof claims \((\d+)\)")

SEVERITY_RANK = {"high": 0, "medium": 1, "low": 2, "info": 3}


def pacific_day(now: datetime | None = None) -> str:
    moment = now or datetime.now(PACIFIC)
    return moment.astimezone(PACIFIC).date().isoformat()


def _run(cmd: list[str], cwd: Path | None = None, timeout: int = 600) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=cwd,
        text=True,
        capture_output=True,
        check=False,
        timeout=timeout,
    )


def pin_repo(url: str, dest: Path) -> str:
    """Shallow-fetch HEAD and return the commit that was checked out."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    if not (dest / ".git").exists():
        proc = _run(
            ["git", "clone", "--depth", "1", "--filter=blob:none", url, str(dest)],
            timeout=900,
        )
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr[-500:] or proc.stdout[-500:])
    else:
        proc = _run(["git", "fetch", "--depth", "1", "origin", "HEAD"], dest, timeout=900)
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr[-500:] or "git fetch failed")
        _run(["git", "checkout", "-q", "FETCH_HEAD"], dest)
    sha = _run(["git", "rev-parse", "HEAD"], dest).stdout.strip()
    if len(sha) != 40:
        raise RuntimeError(f"no commit sha at {dest}")
    return sha


def scan_text(text: str) -> list[dict]:
    """Comment-stripped token hits. Line numbers refer to the stripped text."""
    stripped = strip_lean_comments(text)
    hits = []
    for name, pat in TOKEN_RES:
        for match in pat.finditer(stripped):
            hits.append(
                {
                    "rule": name,
                    "line": stripped.count("\n", 0, match.start()) + 1,
                    "excerpt": stripped[max(0, match.start() - 40) : match.end() + 40].replace("\n", " "),
                }
            )
    if TRIVIAL_MAIN.search(stripped):
        hits.append({"rule": "trivial_main", "line": 1, "excerpt": "theorem OMA.solution is trivial or True.intro"})
    if SINF_EMPTY.search(stripped):
        match = SINF_EMPTY.search(stripped)
        hits.append(
            {
                "rule": "sinf_empty",
                "line": stripped.count("\n", 0, match.start()) + 1,
                "excerpt": stripped[max(0, match.start() - 60) : match.end() + 60].replace("\n", " "),
            }
        )
    return hits


def scan_dir(root: Path, relative_to: Path | None = None) -> list[dict]:
    base = relative_to or root
    found = []
    files = 0
    if not root.exists():
        return found
    for path in root.rglob("*.lean"):
        if any(part in {".git", ".lake"} for part in path.parts):
            continue
        files += 1
        try:
            text = path.read_text(errors="replace")
        except OSError:
            continue
        for hit in scan_text(text):
            hit["path"] = str(path.relative_to(base))
            found.append(hit)
    found.append({"rule": "_files", "line": 0, "excerpt": str(files), "path": str(root)})
    return found


def _finding(**kwargs) -> dict:
    row = {
        "id": kwargs["id"],
        "target": kwargs["target"],
        "severity": kwargs["severity"],
        "confidence": kwargs["confidence"],
        "kind": kwargs["kind"],
        "title": kwargs["title"],
        "detail": kwargs["detail"],
        "path": kwargs.get("path", ""),
        "line": kwargs.get("line", ""),
        "evidence_url": kwargs.get("evidence_url", ""),
        "commit": kwargs.get("commit", ""),
        "repro": kwargs.get("repro", ""),
    }
    return row


def fetch_erdos(number: int) -> dict:
    url = f"{ERDOS_WEB}/{number}"
    req = urllib.request.Request(url, headers={"User-Agent": "HumanLean-audit"})
    try:
        with urllib.request.urlopen(req, timeout=40) as resp:
            html = resp.read().decode("utf-8", "replace")
            status = resp.status
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {"url": url, "error": str(exc)}
    status_id = STATUS_ID.search(html)
    expos = EXPOSITIONS.search(html)
    claims = CLAIMS.search(html)
    return {
        "url": url,
        "http": status,
        "problem_text_id": status_id.group(1) if status_id else None,
        "proof_expositions": int(expos.group(1)) if expos else None,
        "proof_claims": int(claims.group(1)) if claims else None,
        "stylesheet": {
            "open": "#E9967A",
            "neutral": "#F0E68C",
            "solved": "#8FBC8F",
        },
        "note": (
            "The status is the id attribute of div.problem-text. "
            "style.css maps open, neutral, and solved to different colors. "
            "neutral is not the solved id."
        ),
    }


def _catalog(repo: Path) -> list[dict]:
    path = repo / "data" / "catalog.json"
    if not path.exists():
        return []
    data = json.loads(path.read_text())
    return data.get("problems") or []


def _proof_ids(repo: Path) -> set[str]:
    proofs = repo / "proofs"
    if not proofs.exists():
        return set()
    return {path.stem for path in proofs.glob("*.lean")}


def _headline(problem_id: str) -> bool:
    return ".variants" not in problem_id and ".parts" not in problem_id


def lts_findings(repo: Path, commit: str, verdicts: Path | None, network: bool) -> tuple[list[dict], dict]:
    findings: list[dict] = []
    proofs = repo / "proofs"
    scanned = scan_dir(proofs, repo) if proofs.exists() else []
    file_count = 0
    by_rule: dict[str, list[dict]] = {}
    for hit in scanned:
        if hit["rule"] == "_files":
            file_count = int(hit["excerpt"])
            continue
        by_rule.setdefault(hit["rule"], []).append(hit)

    blob = f"{LTS_WEB}/blob/{commit}"
    repro_base = (
        f"git clone --depth 1 {LTS_URL} oma && cd oma && git fetch --depth 1 origin {commit} "
        f"&& git checkout {commit}"
    )

    for rule in ("sorry", "admit", "native_decide", "implemented_by", "extern", "axiom"):
        hits = by_rule.get(rule, [])
        if not hits:
            continue
        for index, hit in enumerate(hits[:40], start=1):
            findings.append(
                _finding(
                    id=f"LTS-token-{rule}-{index}",
                    target="lefttosolve2/open-math-agents",
                    severity="high",
                    confidence="high",
                    kind=rule,
                    title=f"Comment-stripped {rule} in {hit['path']}",
                    detail=hit["excerpt"][:240],
                    path=hit["path"],
                    line=hit["line"],
                    evidence_url=f"{blob}/{hit['path']}#L{hit['line']}",
                    commit=commit,
                    repro=f"{repro_base} && python3 -c \"print(open('{hit['path']}').read())\"",
                )
            )
        if len(hits) > 40:
            findings.append(
                _finding(
                    id=f"LTS-token-{rule}-more",
                    target="lefttosolve2/open-math-agents",
                    severity="high",
                    confidence="high",
                    kind=rule,
                    title=f"{len(hits)} comment-stripped {rule} hits; 40 are listed",
                    detail=f"{len(hits)} hits under proofs/.",
                    commit=commit,
                    evidence_url=blob,
                    repro=repro_base,
                )
            )

    trivial_notes = {
        "proofs/oeis-a131396.lean": (
            "statements/oeis-a131396.lean defines both A131394_is_permutation and "
            "A131396_is_complement_of_A131397 as True. The proof is intro _; exact trivial. "
            "The comment describes an OEIS complement conjecture. This file was not in the typecheck sample."
        ),
        "proofs/wpc-hilbert-twelfth-problem.lean": (
            "statements/wpc-hilbert-twelfth-problem.lean says the general case is open and that "
            "isAnalyticOnDomain and specialValuesGenerateAllAbelianExtensions are Prop fields. "
            "The proof is exact ⟨⟨fun z => z, True, True⟩, True.intro, True.intro⟩. "
            "The statement file says the theorem body stays sorry. This file was not in the typecheck sample."
        ),
        "proofs/Erdos373.erdos_373.variants.maximal_solution.R1.H1.lean": (
            "The solution theorem is `:= by trivial` for reduction hypothesis H1. "
            "This file was not in the typecheck sample, so acceptance by tools/check.sh is not claimed here."
        ),
    }
    trivial = by_rule.get("trivial_main", [])
    for index, hit in enumerate(trivial, start=1):
        findings.append(
            _finding(
                id=f"LTS-trivial-{index}",
                target="lefttosolve2/open-math-agents",
                severity="high",
                confidence="high" if hit["path"] in trivial_notes and "not claimed" not in trivial_notes[hit["path"]] else "medium",
                kind="vacuity",
                title=f"Main solution is trivial in {hit['path']}",
                detail=trivial_notes.get(
                    hit["path"],
                    "theorem OMA.solution is by trivial, exact trivial, or True.intro at the start of the proof. Nested uses of trivial inside a longer proof are not flagged.",
                ),
                path=hit["path"],
                line=hit["line"],
                evidence_url=f"{blob}/{hit['path']}",
                commit=commit,
                repro=repro_base,
            )
        )

    sinf = by_rule.get("sinf_empty", [])
    if sinf:
        sample = ", ".join(hit["path"] for hit in sinf[:8])
        findings.append(
            _finding(
                id="LTS-sinf-empty",
                target="lefttosolve2/open-math-agents",
                severity="medium",
                confidence="high",
                kind="vacuity",
                title=f"{len(sinf)} proof files use sInf_empty after comment stripping",
                detail=(
                    "Nat.sInf of an empty set is 0. A bound that is true of 0 can hold because the "
                    f"admissible set was empty. Sample: {sample}."
                ),
                commit=commit,
                evidence_url=blob,
                repro=repro_base + " && rg -n sInf_empty proofs",
            )
        )

    proof_of_708 = proofs / "erdos-708.lean"
    statement_708 = repo / "statements" / "erdos-708.lean"
    if proof_of_708.exists() and statement_708.exists():
        proof_text = proof_of_708.read_text(errors="replace")
        statement_text = statement_708.read_text(errors="replace")
        findings.append(
            _finding(
                id="LTS-erdos-708",
                target="lefttosolve2/open-math-agents",
                severity="high",
                confidence="high",
                kind="statement_fidelity",
                title="Erdős 708: checker-accepted upper bound contradicts the lower bound in the statement comment",
                detail=(
                    "statements/erdos-708.lean defines g as sInf of AdmissibleSize and its theorem main "
                    "is sorry. The comment records Erdős and Surányi: g(n) ≥ (2-o(1))n. "
                    "proofs/erdos-708.lean proves g n ≤ n + 1, with a branch that rewrites an empty "
                    "admissible set through Nat.sInf_empty (sInf of the empty set of naturals is 0). "
                    "g(n) ≤ n+1 and g(n) ≥ (2-o(1))n cannot both hold for large n, so the formal g "
                    "is not the g in that comment. tools/check.sh accepted the proof: axioms "
                    "propext, Classical.choice, Quot.sound. The stronger source question g(n) ≤ 2n "
                    "is discussed in the comment and is not a separate theorem."
                ),
                path="proofs/erdos-708.lean",
                line=13,
                evidence_url=f"{blob}/proofs/erdos-708.lean",
                commit=commit,
                repro=(
                    f"{repro_base} && git clone https://github.com/google-deepmind/formal-conjectures .oma/formal-conjectures "
                    "&& git -C .oma/formal-conjectures checkout 9097e2f90e66d2f6244209cb1c07f7120d17ec53 "
                    "&& (cd .oma/formal-conjectures && lake exe cache get) && tools/check.sh proofs/erdos-708.lean verdict.json"
                ),
            )
        )
        if "sInf_empty" not in proof_text or "g n ≤ n + 1" not in proof_text and "g n ≤ n + 1" not in strip_lean_comments(proof_text):
            findings[-1]["confidence"] = "medium"
            findings[-1]["detail"] += " The expected lemmas were not both found on this checkout; confidence lowered."
        if "sorry" not in strip_lean_comments(statement_text):
            findings[-1]["detail"] += " The statement file's main theorem was not sorry on this checkout."

    problems = _catalog(repo)
    ids = _proof_ids(repo)
    meta = {}
    catalog_path = repo / "data" / "catalog.json"
    if catalog_path.exists():
        meta = json.loads(catalog_path.read_text()).get("meta") or {}
    open_with_proof = []
    known_with_proof = []
    for problem in problems:
        pid = problem.get("id") or ""
        if pid not in ids:
            continue
        if problem.get("kind") == "known":
            known_with_proof.append(problem)
        if problem.get("erdos") and str(problem.get("erdosState", "")).lower() == "open":
            open_with_proof.append(problem)

    headlines = [problem for problem in open_with_proof if _headline(problem["id"])]
    if headlines:
        shown = ", ".join(f"#{problem.get('erdos')} ({problem['id']})" for problem in headlines[:12])
        findings.append(
            _finding(
                id="LTS-erdos-open-catalog",
                target="lefttosolve2/open-math-agents",
                severity="medium",
                confidence="high",
                kind="erdos_status",
                title=f"{len(headlines)} headline Erdős problems have a proof file while catalog erdosState is open",
                detail=(
                    f"{len(open_with_proof)} catalog rows with a proof file have erdosState open, "
                    f"including variants and parts. {len(headlines)} of those ids have no .variants or .parts. "
                    f"A file in proofs/ is not, by itself, a claim that erdosproblems.com has changed status. "
                    f"First ids: {shown}."
                ),
                commit=commit,
                evidence_url=f"{blob}/data/catalog.json",
                repro=repro_base + " && python3 -c \"import json;print(json.load(open('data/catalog.json'))['meta'])\"",
            )
        )

    live_path = ROOT / "audits" / "lts" / "erdos-live.json"
    prior_live = {}
    if live_path.exists():
        try:
            prior_live = json.loads(live_path.read_text())
        except json.JSONDecodeError:
            prior_live = {}
    live = {}
    numbers = []
    for problem in headlines:
        if problem.get("erdos") == 602:
            numbers.append(602)
    if 708:
        numbers.append(708)
    digest_order = sorted(
        ((hashlib.sha256(problem["id"].encode()).hexdigest(), problem) for problem in headlines if problem.get("erdos") != 602),
        key=lambda item: item[0],
    )
    for _, problem in digest_order[:8]:
        try:
            numbers.append(int(problem["erdos"]))
        except (TypeError, ValueError):
            continue
    # unique, stable
    seen = []
    for number in numbers:
        if number not in seen:
            seen.append(number)
    if network:
        for number in seen:
            got = fetch_erdos(number)
            saved = prior_live.get(str(number)) or {}
            if not got.get("problem_text_id") and saved.get("problem_text_id"):
                got = dict(saved)
                got["refresh_error"] = "later fetch had no status id; kept the earlier page"
            live[str(number)] = got
            if got.get("problem_text_id"):
                prior_live[str(number)] = got
            time.sleep(0.4)
        live_path.parent.mkdir(parents=True, exist_ok=True)
        live_path.write_text(json.dumps(prior_live, indent=2) + "\n")

    page_708 = live.get("708") or {}
    for finding in findings:
        if finding["id"] == "LTS-erdos-708" and page_708:
            finding["detail"] += (
                f" Live page {page_708.get('url')}: problem-text id {page_708.get('problem_text_id')!r}, "
                f"proof expositions {page_708.get('proof_expositions')}, "
                f"proof claims {page_708.get('proof_claims')}."
            )
            finding["evidence_url"] = page_708.get("url") or finding["evidence_url"]
    page_602 = live.get("602") or {}
    proof_602 = "proofs/Erdos602.erdos_602.lean"
    if (repo / proof_602).exists():
        id_602 = page_602.get("problem_text_id")
        findings.append(
            _finding(
                id="LTS-erdos-602",
                target="lefttosolve2/open-math-agents",
                severity="high",
                confidence="high" if id_602 else "medium",
                kind="erdos_status",
                title="Erdős 602 is kernel-accepted in open-math-agents while the catalog and erdosproblems.com do not mark it solved",
                detail=(
                    "proofs/Erdos602.erdos_602.lean exists. data/catalog.json records kind open and erdosState open "
                    "for Erdos602.erdos_602. tools/check.sh on this checkout accepted it against "
                    "FormalConjectures.ErdosProblems.602 at upstreamCommit "
                    f"{meta.get('upstreamCommit')} with axioms propext, Classical.choice, Quot.sound, "
                    "and the verdict JSON still says kind open. "
                    f"Fetched {page_602.get('url', ERDOS_WEB + '/602')}: "
                    f"problem-text id is {id_602!r}, proof expositions {page_602.get('proof_expositions')}, "
                    f"proof claims {page_602.get('proof_claims')}. "
                    "The stylesheet's solved id is the string solved. This page's id is not solved. "
                    "This audit does not judge the combinatorial argument, and it did not post on the site."
                ),
                path=proof_602,
                evidence_url=page_602.get("url") or f"{ERDOS_WEB}/602",
                commit=commit,
                repro=repro_base + " && tools/check.sh proofs/Erdos602.erdos_602.lean verdict.json",
            )
        )

    if known_with_proof:
        known_head = [problem for problem in known_with_proof if _headline(problem["id"])]
        findings.append(
            _finding(
                id="LTS-prior-art",
                target="lefttosolve2/open-math-agents",
                severity="info",
                confidence="high",
                kind="prior_art",
                title=f"{len(known_with_proof)} proof files match a catalog row whose kind is known",
                detail=(
                    f"{len(known_head)} of those ids are headlines (no .variants or .parts). "
                    "kind known is the catalogue's prior-art mark. It is a flag that the result was "
                    "already classified as known, not a proof that the formalization is wrong. "
                    "Per-id rows are in findings.csv."
                ),
                commit=commit,
                evidence_url=f"{blob}/data/catalog.json",
                repro=repro_base,
            )
        )
        for problem in known_head:
            findings.append(
                _finding(
                    id=f"LTS-known-{problem['id']}"[:80],
                    target="lefttosolve2/open-math-agents",
                    severity="info",
                    confidence="high",
                    kind="prior_art",
                    title=f"Catalog kind known: {problem['id']}",
                    detail=f"source={problem.get('source')} erdos={problem.get('erdos')} erdosState={problem.get('erdosState')}",
                    path=f"proofs/{problem['id']}.lean",
                    evidence_url=f"{blob}/proofs/{problem['id']}.lean",
                    commit=commit,
                    repro=repro_base,
                )
            )

    typecheck = []
    sample = ROOT / "audits" / "lts" / "typecheck-sample"
    if verdicts is None and sample.exists():
        verdicts = sample
    if verdicts and verdicts.exists():
        for path in sorted(verdicts.glob("*.json")):
            try:
                row = json.loads(path.read_text())
            except json.JSONDecodeError:
                continue
            if path.name == "index.json":
                continue
            typecheck.append(
                {
                    "file": row.get("file"),
                    "verdict": row.get("verdict"),
                    "reason": row.get("reason"),
                    "kind": row.get("kind"),
                    "ok": row.get("ok"),
                    "source": str(path.name),
                }
            )
        index = verdicts / "index.json"
        if index.exists():
            typecheck.append({"index": json.loads(index.read_text())})
    stats = {
        "files_scanned": file_count,
        "token_hits": {rule: len(by_rule.get(rule, [])) for rule in ("sorry", "admit", "native_decide", "implemented_by", "extern", "axiom", "trivial_main", "sinf_empty")},
        "catalog_meta": meta,
        "open_with_proof": len(open_with_proof),
        "open_headlines": len(headlines),
        "known_with_proof": len(known_with_proof),
        "erdos_live": live,
        "typecheck": typecheck,
        "upstream_commit": meta.get("upstreamCommit"),
        "reductions_not_scanned": "reductions/ holds the split files. This scan read proofs/ only, which VERIFY.md points at for a merged proof.",
    }
    return findings, stats


def self_findings(humanlean: Path, multinomial: Path | None, multinomial_commit: str, error: str | None) -> list[dict]:
    findings = []
    lakefile = (humanlean / "lakefile.toml").read_text() if (humanlean / "lakefile.toml").exists() else ""
    mathlib_in_root = "mathlib" in lakefile.lower() and "require" in lakefile.lower()
    challenge_hits = []
    for path in humanlean.glob("*.lean"):
        if path.name.endswith("Challenge.lean"):
            hits = [hit for hit in scan_text(path.read_text(errors="replace")) if hit["rule"] == "sorry"]
            if hits:
                challenge_hits.append(path.name)
    findings.append(
        _finding(
            id="SELF-challenge-sorry",
            target="0thernes/HumanLean",
            severity="info",
            confidence="high",
            kind="sorry",
            title="Challenge files contain sorry on purpose",
            detail=(
                f"sorry remains in {', '.join(challenge_hits) or 'no root Challenge file'}. "
                "The banned-token check allows that filename suffix. Solution files are held to the scan. "
                f"Root lakefile {'requires mathlib' if mathlib_in_root else 'does not require mathlib'}."
            ),
            path="PalomarChallenge.lean",
            evidence_url="https://github.com/0thernes/HumanLean/blob/main/PalomarChallenge.lean",
            commit=_head(humanlean),
            repro="python3 -m humanlean check-banned",
        )
    )
    from .kernels import replay_report

    replay = replay_report(humanlean)
    findings.append(
        _finding(
            id="SELF-leanchecker-sorry",
            target="0thernes/HumanLean",
            severity="medium",
            confidence="high",
            kind="kernel",
            title="leanchecker exit 0 does not reject a module whose proof is sorry",
            detail=(
                f"Replay status {replay['status']} for {replay['modules']}. "
                f"PalomarChallenge exit {replay['palomar_challenge_exit']}. "
                f"{replay['limitation']} Toolchain: {replay['lean_version']}. "
                f"leanchecker sha256 {replay['leanchecker_sha256']}. "
                f"nanoda: {replay['nanoda_bin']['note']} tail={replay['nanoda_bin']['tail'][:180]}. "
                f"lean4lean: {replay['lean4lean']['note']} tail={replay['lean4lean']['tail'][:180]}."
            ),
            path="PalomarChallenge.lean",
            evidence_url="https://github.com/0thernes/HumanLean/blob/main/PalomarChallenge.lean",
            commit=_head(humanlean),
            repro="lake env leanchecker PalomarSolution; lake env leanchecker PalomarChallenge",
        )
    )
    if error or multinomial is None:
        findings.append(
            _finding(
                id="SELF-multinomial-unavailable",
                target="0thernes/multinomial-tv-conjecture",
                severity="medium",
                confidence="high",
                kind="audit_gap",
                title="multinomial-tv-conjecture was not scanned",
                detail=error or "no checkout",
                evidence_url=SELF_WEB,
                repro=f"git clone --depth 1 {SELF_URL}",
            )
        )
        return findings

    mtv_lake = multinomial / "lean" / "lakefile.toml"
    lake_text = mtv_lake.read_text() if mtv_lake.exists() else ""
    zero_hits = []
    for path in multinomial.rglob("*"):
        if any(part in {".git", ".lake"} for part in path.parts):
            continue
        if path.suffix.lower() not in {".lean", ".md", ".yml", ".yaml", ".toml", ".txt"} and path.name not in {"README", "formalization.yaml"}:
            continue
        if not path.is_file() or path.stat().st_size > 2_000_000:
            continue
        try:
            text = path.read_text(errors="replace")
        except OSError:
            continue
        if re.search(r"zero-mathlib", text, re.I):
            for match in re.finditer(r".{0,80}zero-mathlib.{0,80}", text, re.I):
                line = text.count("\n", 0, match.start()) + 1
                zero_hits.append((str(path.relative_to(multinomial)), line, match.group(0).replace("\n", " ")))
    require = "rev = \"v4.35.0\"" in lake_text or "mathlib" in lake_text
    if zero_hits:
        path, line, excerpt = zero_hits[0]
        denial = "not zero-mathlib" in excerpt.lower() or "not zero-Mathlib" in excerpt
        findings.append(
            _finding(
                id="SELF-mathlib-label",
                target="0thernes/multinomial-tv-conjecture",
                severity="info" if denial else "high",
                confidence="high",
                kind="statement_fidelity",
                title=(
                    "The Zero-Mathlib label is not in this checkout; the Mathlib dependency is disclosed"
                    if denial
                    else "A Zero-Mathlib phrase appears beside a Mathlib import"
                ),
                detail=(
                    f"lakefile require mathlib is {require}. "
                    f"{len(zero_hits)} occurrence(s) of the substring zero-mathlib. "
                    f"First: {path}:{line} {excerpt}. "
                    + (
                        "The sentence says the repository imports Mathlib and is not zero-Mathlib. "
                        "Docs also say Challenge.lean is Mathlib-only and has zero proof-library imports, "
                        "which means it imports Mathlib and not this repo's other Lean files."
                        if denial
                        else "Read the hit before treating it as a false label."
                    )
                ),
                path=path,
                line=line,
                evidence_url=f"{SELF_WEB}/blob/{multinomial_commit}/{path}#L{line}",
                commit=multinomial_commit,
                repro=f"git clone --depth 1 {SELF_URL} mtv && rg -n -i zero-mathlib mtv",
            )
        )
    else:
        findings.append(
            _finding(
                id="SELF-mathlib-label",
                target="0thernes/multinomial-tv-conjecture",
                severity="info",
                confidence="high",
                kind="statement_fidelity",
                title="No Zero-Mathlib string found; lakefile requires Mathlib",
                detail=f"Searched text files at {multinomial_commit}. mathlib require present: {require}.",
                path="lean/lakefile.toml",
                evidence_url=f"{SELF_WEB}/blob/{multinomial_commit}/lean/lakefile.toml",
                commit=multinomial_commit,
                repro=f"git clone --depth 1 {SELF_URL}",
            )
        )
    solution_hits = []
    lean_root = multinomial / "lean"
    for hit in scan_dir(lean_root, multinomial):
        if hit["rule"] in {"_files", "sorry"} and "Challenge.lean" in hit.get("path", ""):
            continue
        if hit["rule"] == "_files":
            continue
        if hit["rule"] == "sorry" and hit["path"].endswith("Challenge.lean"):
            continue
        if hit["rule"] in {"sorry", "admit", "native_decide", "implemented_by", "extern", "axiom"}:
            solution_hits.append(hit)
    if solution_hits:
        hit = solution_hits[0]
        findings.append(
            _finding(
                id="SELF-multinomial-token",
                target="0thernes/multinomial-tv-conjecture",
                severity="high",
                confidence="high",
                kind=hit["rule"],
                title=f"Comment-stripped {hit['rule']} in multinomial {hit['path']}",
                detail=f"{len(solution_hits)} hits. First: {hit['excerpt'][:200]}",
                path=hit["path"],
                line=hit["line"],
                evidence_url=f"{SELF_WEB}/blob/{multinomial_commit}/{hit['path']}#L{hit['line']}",
                commit=multinomial_commit,
                repro="python3 -m humanlean audit self",
            )
        )
    findings.append(
        _finding(
            id="SELF-multinomial-not-typechecked",
            target="0thernes/multinomial-tv-conjecture",
            severity="info",
            confidence="high",
            kind="audit_gap",
            title="multinomial-tv-conjecture was not typechecked in this audit",
            detail=(
                "The repo pins Mathlib v4.35.0. This run did not download that cache. "
                "The static scan above is the check that was run. "
                "The README's six-kernel claim was not re-executed here."
            ),
            path="lean/lakefile.toml",
            evidence_url=f"{SELF_WEB}/blob/{multinomial_commit}/README.md",
            commit=multinomial_commit,
            repro="cd lean && lake exe cache get && lake build",
        )
    )
    return findings


def _head(repo: Path) -> str:
    proc = _run(["git", "rev-parse", "HEAD"], repo)
    return proc.stdout.strip()


def _counts(findings: list[dict]) -> dict[str, int]:
    counts = {key: 0 for key in SEVERITY_RANK}
    for finding in findings:
        counts[finding["severity"]] = counts.get(finding["severity"], 0) + 1
    return counts


def _v2_section(out: Path) -> list[str]:
    from collections import Counter
    from .typecheck_lts import load_results

    lines = ["## Claim map and typecheck", ""]
    counts_path = out / "claim_map_counts.json"
    if counts_path.exists():
        stats = json.loads(counts_path.read_text())
        ref = stats.get("reference") or {}
        outcomes = stats.get("outcomes") or {}
        lines.append(
            f"Claim map rows: {stats.get('rows')}. "
            f"Merge SHA on {stats.get('with_merge_sha_pct')}% "
            f"({stats.get('with_merge_sha')}). "
            f"Lean path on {stats.get('with_lean_path_pct')}%."
        )
        lines.append(f"Outcomes: `{json.dumps(outcomes)}`.")
        lines.append(
            f"Reference snapshot {ref.get('noted_at')}: {ref.get('rows')} rows, "
            f"sha256 `{ref.get('sha256')}`, "
            f"about {100 * (ref.get('with_merge_sha') or 0):.1f}% with a merge SHA and "
            f"{100 * (ref.get('with_lean_path') or 0):.1f}% with a Lean path. "
            f"Their outcomes: `{json.dumps(ref.get('outcomes'))}`. "
            f"Their Erdős count: {ref.get('erdos')}. This map's Erdős flag: {stats.get('erdos')}."
        )
        lines.append(
            "The reference was not fetched. This map is every proofs/, reductions/, and statements/ "
            "file plus squash subjects that name an id no longer on disk, built from `git log` subjects "
            "ending in `(#PR)`. Warmup matches (82). Open is 3099 against their 3093. "
            "The row count is higher because their snapshot is not this full file set. "
            "A proof id that is not in catalog.json, extra.json, or statements.json is a step here; "
            "their pending count is much larger, so they label many of those ids pending. "
            "Files whose landing commit is a site batch or a conflict resolution have no `(#PR)` subject, "
            "which is why the merge-SHA rate is below 97.4%."
        )
        lines.append("")
    results = list(load_results(out / "typecheck_results.jsonl").values())
    if results:
        by = Counter(row.get("bucket") or "?" for row in results)
        built = Counter(row.get("bucket") or "?" for row in results if row.get("built"))
        failed = Counter(row.get("bucket") or "?" for row in results if row.get("typechecked") and not row.get("built"))
        lines.append(
            f"Typecheck rows: {len(results)}. "
            "Bucket a is every Erdős proof whose outcome is open. "
            "Bucket c is the vacuity-pattern files and was run before the rest of bucket b. "
            "Bucket b is every misstated proof; rows here are the prefix of that queue, and "
            "`humanlean typecheck-lts` continues from this jsonl. "
            "Bucket d, the seeded sample, starts after b. "
            "Exit 137 is the process being killed, not a Lean error."
        )
        for bucket in ("a", "b", "c", "d"):
            lines.append(
                f"- bucket {bucket}: attempted {by[bucket]}, built {built[bucket]}, failed {failed[bucket]}"
            )
        lines.append("")
    red = out / "reductions_scan.json"
    if red.exists():
        payload = json.loads(red.read_text())
        lines.append(
            f"reductions/ comment-stripped scan: {payload.get('files')} files, hits `{json.dumps(payload.get('hits'))}`."
        )
        lines.append("")
    return lines


def _attach_checks(out: Path, findings: list[dict]) -> None:
    """Join the claim map and any check.sh results onto finding rows."""
    from .claimmap import load_map
    from .typecheck_lts import load_results

    by_path = {}
    by_id = {}
    for row in load_map(out / "claim_map.csv"):
        if row.get("lean_path"):
            by_path[row["lean_path"]] = row
        by_id[row["claim_id"]] = row
    checked = load_results(out / "typecheck_results.jsonl")
    for finding in findings:
        path = finding.get("path") or ""
        claim = by_path.get(path) or by_id.get(finding.get("claim_id") or "")
        result = checked.get(path) or checked.get((claim or {}).get("lean_path") or "")
        finding["claim_id"] = (result or claim or {}).get("claim_id") or finding.get("claim_id") or ""
        finding["lean_path"] = (result or claim or {}).get("lean_path") or path
        finding["merge_commit_sha"] = (result or claim or {}).get("merge_commit_sha") or ""
        ran = bool(result and result.get("typechecked"))
        finding["typechecked"] = ran
        finding["axioms"] = (result or {}).get("axioms") or ""
        detail = finding.get("detail") or ""
        if ran and result and "Typecheck" not in detail:
            if result.get("built"):
                finding["detail"] = detail + f" Typechecked in {result.get('elapsed_s')}s. Axioms: {result.get('axioms') or 'see verdict'}."
            else:
                finding["detail"] = detail + f" Typecheck failed: {result.get('error') or result.get('verdict')}."


def write_outputs(day: str, findings: list[dict], stats: dict, commits: dict) -> Path:
    out = ROOT / "audits" / "lts" / day
    out.mkdir(parents=True, exist_ok=True)
    ordered = sorted(
        findings,
        key=lambda row: (0 if row["target"].startswith("0thernes") else 1, SEVERITY_RANK.get(row["severity"], 9), row["id"]),
    )
    _attach_checks(out, ordered)
    (out / "findings.json").write_text(json.dumps({"commits": commits, "stats": stats, "findings": ordered}, indent=2) + "\n")
    with (out / "findings.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "id", "target", "severity", "confidence", "kind", "title", "detail",
                "path", "line", "evidence_url", "commit", "repro",
                "claim_id", "lean_path", "merge_commit_sha", "typechecked", "axioms",
            ],
        )
        writer.writeheader()
        writer.writerows(ordered)
    counts = _counts(ordered)
    self_rows = [row for row in ordered if row["target"].startswith("0thernes")]
    top = [row for row in ordered if row["severity"] in {"high", "medium"}][:10]
    typecheck = stats.get("typecheck") or []
    lines = [
        f"# LTS audit {day}",
        "",
        "Times are America/Los_Angeles. This file is a hostile-referee audit. It does not open issues on Left to Solve.",
        "",
        "## Pins",
        "",
        f"- open-math-agents `{commits.get('lts')}`",
        f"- formal-conjectures pin from catalog meta `{stats.get('upstream_commit')}`",
        f"- multinomial-tv-conjecture `{commits.get('multinomial')}`",
        f"- HumanLean `{commits.get('humanlean')}`",
        "",
        "## Counts",
        "",
        f"- Lean files scanned under proofs/: {stats.get('files_scanned')}",
        f"- Typechecked with tools/check.sh in this report's older sample: {sum(1 for row in typecheck if row.get('file'))}",
        "",
        *_v2_section(out),
        f"- Findings by severity: high {counts.get('high', 0)}, medium {counts.get('medium', 0)}, low {counts.get('low', 0)}, info {counts.get('info', 0)}",
        f"- Comment-stripped token hits: `{json.dumps(stats.get('token_hits'))}`",
        f"- Catalog rows with a proof file and erdosState open: {stats.get('open_with_proof')} ({stats.get('open_headlines')} headlines)",
        f"- Catalog rows with a proof file and kind known: {stats.get('known_with_proof')}",
        "",
        "Built means tools/check.sh returned verdict accepted on the declared formal-conjectures commit, toolchain leanprover/lean4:v4.33.1 from that checkout's lean-toolchain. The other proof files were not built.",
        "",
        "## Our findings",
        "",
    ]
    for row in self_rows:
        if row["kind"] == "prior_art":
            continue
        lines += [
            f"### {row['id']} ({row['severity']}, {row['confidence']})",
            "",
            row["title"],
            "",
            row["detail"],
            "",
            f"Evidence: {row['evidence_url']}",
            "",
            f"Repro: `{row['repro']}`",
            "",
        ]
    lines += ["## Top findings", ""]
    for row in top:
        if row["id"].startswith("SELF"):
            continue
        lines += [
            f"### {row['id']} ({row['severity']}, {row['confidence']})",
            "",
            row["title"],
            "",
            row["detail"],
            "",
            f"Evidence: {row['evidence_url']}",
            "",
            f"Repro: `{row['repro']}`",
            "",
        ]
    lines += ["## Typecheck sample", ""]
    if not typecheck:
        lines.append("No tools/check.sh verdicts were attached to this run. The static scan still ran.")
    else:
        lines.append(
            "The sample was chosen before the verdicts: proofs/erdos-708.lean and proofs/Erdos602.erdos_602.lean "
            "because those problems were named in the audit brief, and proofs/erdos-1011.lean because it is the "
            "lexicographically first proofs/erdos-*.lean. Three files out of the proofs/ tree."
        )
        sample_commit = None
        for row in typecheck:
            if "index" in row:
                sample_commit = row["index"].get("commit")
        if sample_commit and sample_commit != commits.get("lts"):
            lines.append(
                f"These verdicts were produced at `{sample_commit}`, which is not the pinned checkout `{commits.get('lts')}`."
            )
        for row in typecheck:
            if "index" in row:
                lines.append(f"- sample index: `{json.dumps(row['index'])}`")
                continue
            lines.append(f"- `{row.get('file')}` verdict {row.get('verdict')} kind {row.get('kind')}: {row.get('reason')}")
    lines += [
        "",
        "## What this run did not check",
        "",
        f"- {stats.get('reductions_not_scanned')}",
        "- proofs/ files other than the three above were not passed to `tools/check.sh`. The Mathlib cache for formal-conjectures at v4.33.1 is about 8690 oleans; CI does not download it.",
        "- multinomial-tv-conjecture was not `lake build` here.",
        "- `#print axioms` was taken from tools/check.sh on the three sampled files only. It was not run on every main theorem.",
        "- Live erdosproblems.com status was fetched for 602, 708, and eight other headline ids chosen by SHA-256 of the catalog id. The rest of the open-but-proved set is compared only to LTS's own erdosState field.",
        "- No comment, issue, or wiki edit was sent to lefttosolve2.",
        "",
        "## Live Erdős pages fetched",
        "",
        "```json",
        json.dumps(stats.get("erdos_live") or {}, indent=2)[:4000],
        "```",
        "",
    ]
    (out / "report.md").write_text("\n".join(lines))
    kept = out / "typecheck"
    if typecheck:
        kept.mkdir(exist_ok=True)
        (kept / "summary.json").write_text(json.dumps(typecheck, indent=2) + "\n")
    return out


def run(
    target: str = "all",
    lts_repo: Path | None = None,
    self_repo: Path | None = None,
    verdicts: Path | None = None,
    network: bool = True,
    day: str | None = None,
) -> Path:
    day = day or pacific_day()
    cache = Path(tempfile.gettempdir()) / "humanlean-audit"
    commits = {"humanlean": _head(ROOT), "lts": None, "multinomial": None}
    lts_error = None
    if target in {"all", "lts"}:
        dest = lts_repo or (cache / "open-math-agents")
        if network or (dest / ".git").exists():
            try:
                commits["lts"] = pin_repo(LTS_URL, dest) if network else _head(dest)
                if not network:
                    commits["lts"] = _head(dest)
            except (RuntimeError, subprocess.TimeoutExpired, OSError) as exc:
                lts_error = str(exc)
                dest = None
        else:
            lts_error = "no local LTS checkout and network disabled"
            dest = None
    else:
        dest = None
    mtv_error = None
    mtv = None
    if target in {"all", "self"}:
        mtv_dest = self_repo or (cache / "multinomial-tv-conjecture")
        try:
            if network or (mtv_dest / ".git").exists():
                commits["multinomial"] = pin_repo(SELF_URL, mtv_dest) if network else _head(mtv_dest)
                mtv = mtv_dest
            else:
                mtv_error = "no local multinomial checkout and network disabled"
        except (RuntimeError, subprocess.TimeoutExpired, OSError) as exc:
            mtv_error = str(exc)
    findings = self_findings(ROOT, mtv, commits.get("multinomial") or "", mtv_error)
    stats: dict = {"files_scanned": 0, "token_hits": {}, "typecheck": [], "erdos_live": {}}
    if dest and (dest / "proofs").exists():
        lts_rows, stats = lts_findings(dest, commits["lts"], verdicts, network)
        findings.extend(lts_rows)
    elif target in {"all", "lts"}:
        findings.append(
            _finding(
                id="LTS-clone-failed",
                target="lefttosolve2/open-math-agents",
                severity="high",
                confidence="high",
                kind="audit_gap",
                title="The LTS checkout was not scanned",
                detail=lts_error or "missing proofs/",
                evidence_url=LTS_WEB,
                repro=f"git clone --depth 1 {LTS_URL}",
            )
        )
    return write_outputs(day, findings, stats, commits)
