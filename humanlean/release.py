# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Alexander Stephen Donahue

"""humanlean release <claim>: local publishing steps and public no-account APIs.

Does not create accounts, send email, submit preprints, or mint a DOI.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import tarfile
import textwrap
from pathlib import Path

from .provenance import request_swh_save, stamp
from .publish import (
    DOI_PENDING,
    LEGAL_NAME,
    ORCID,
    REPO,
    SOURCE_SHA256,
    citation_search,
    indexing_gaps,
    ipfs_cid_v1,
    missing_citation_draft,
    render_pipeline_md,
    wayback_save,
)
from .util import ROOT, sha256_file


def _claim(claim_id: str) -> dict:
    path = ROOT / "claims" / claim_id / "claim.json"
    if not path.exists():
        known = sorted(p.name for p in (ROOT / "claims").iterdir() if (p / "claim.json").exists())
        raise SystemExit(f"unknown claim {claim_id}. known: {', '.join(known)}")
    return json.loads(path.read_text())


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def build_pdf(doi: str) -> dict:
    tex = ROOT / "paper" / "main.tex"
    src = tex.read_text().replace(DOI_PENDING, doi)
    work = ROOT / "paper" / "build"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    (work / "main.tex").write_text(src)
    pdflatex = shutil.which("pdflatex")
    if not pdflatex:
        return {"status": "pending", "detail": "pdflatex is not installed"}
    log = ""
    for _ in range(2):
        proc = subprocess.run(
            [pdflatex, "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
            cwd=work,
            capture_output=True,
            text=True,
            check=False,
        )
        log = (proc.stdout + proc.stderr)[-1500:]
        if proc.returncode != 0:
            return {"status": "failed", "detail": log}
    pdf = work / "main.pdf"
    pdfa = work / "main-pdfa.pdf"
    gs = shutil.which("gs")
    pdfa_status = "pending: ghostscript missing"
    if gs:
        proc = subprocess.run(
            [
                gs, "-dPDFA=2", "-dBATCH", "-dNOPAUSE", "-dNOOUTERSAVE",
                "-sColorConversionStrategy=RGB", "-sDEVICE=pdfwrite",
                "-dPDFACompatibilityPolicy=1",
                f"-sOutputFile={pdfa}", str(pdf),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        pdfa_status = "wrote main-pdfa.pdf" if proc.returncode == 0 and pdfa.exists() else (
            "pending: " + (proc.stderr or proc.stdout)[-400:]
        )
    return {
        "status": "wrote main.pdf",
        "pdf": str(pdf.relative_to(ROOT)),
        "pdfa": pdfa_status,
        "log_tail": log[-400:],
    }


def _swh_context(commit: str) -> dict:
    anchor = f"swh:1:rev:{commit}" if commit else "swh:1:rev:pending"
    contextual = (
        f"{anchor};origin={REPO};"
        "visit=swh:1:snp:pending;"
        "lines=1-40"
    )
    return {
        "status": "candidate",
        "anchor": anchor,
        "contextual": contextual,
        "note": (
            "The anchor uses the git commit id, which Software Heritage adopts as "
            "swh:1:rev after ingestion. visit is pending. This is not an archive confirmation."
        ),
    }


def _git_head() -> str:
    proc = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=False)
    return proc.stdout.strip()


def release(claim_id: str, doi: str = DOI_PENDING, network: bool = True) -> dict:
    claim = _claim(claim_id)
    if doi != DOI_PENDING:
        _write_doi(doi)
    out = ROOT / "dist" / "releases" / claim_id
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    (ROOT / "docs" / "PUBLISHING_PIPELINE.md").write_text(render_pipeline_md())
    pdf = build_pdf(doi)
    bundle_dir = out / "bundle"
    bundle_dir.mkdir()
    for rel in (
        "NOTICE",
        "LICENSE",
        "docs/LICENSE",
        "CITATION.cff",
        ".zenodo.json",
        "codemeta.json",
        "llms.txt",
        "docs/HOW_TO_CITE.md",
        "docs/how-to-cite.bib",
        "paper/main.tex",
        "site/index.html",
        "claims/" + claim_id + "/claim.json",
        "claims/" + claim_id + "/STATEMENT_FIDELITY.md",
    ):
        src = ROOT / rel
        if src.exists():
            dest = bundle_dir / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(src, dest)
    built_pdf = ROOT / "paper" / "build" / "main.pdf"
    if built_pdf.exists():
        shutil.copy(built_pdf, bundle_dir / "humanlean.pdf")
    pdfa = ROOT / "paper" / "build" / "main-pdfa.pdf"
    if pdfa.exists():
        shutil.copy(pdfa, bundle_dir / "humanlean-pdfa.pdf")
    tar_path = out / "bundle.tar.gz"
    with tarfile.open(tar_path, "w:gz") as tar:
        tar.add(bundle_dir, arcname="humanlean")
    cid = ipfs_cid_v1(tar_path.read_bytes())
    stamps = stamp(ROOT, target=tar_path) if network else {"tsr": "skipped", "ots": "skipped"}
    swh = request_swh_save() if network else {"status": "skipped"}
    wayback = wayback_save(REPO) if network else {"status": "skipped"}
    gaps = indexing_gaps(doi) if network else []
    searches = citation_search() if network else []
    draft = missing_citation_draft(claim_id, doi)
    _write(ROOT / "dist" / "drafts" / f"missing-citation-{claim_id}.txt", draft)
    _write_submit_packages(doi)
    report = {
        "claim": claim_id,
        "honesty": claim.get("honesty"),
        "conditional_part": claim.get("conditional_part"),
        "does_not_prove": claim.get("does_not_prove"),
        "doi": doi,
        "publishing_source_sha256": SOURCE_SHA256,
        "bundle_sha256": sha256_file(tar_path),
        "ipfs_cid_v1": cid,
        "ipfs_pinning": "not done; a pinning token would be required",
        "pdf": pdf,
        "stamps_of_bundle": stamps,
        "swh_save": swh,
        "swhid": _swh_context(_git_head()),
        "wayback": wayback,
        "perma_cc": "requires-Alex; not requested",
        "indexing_gaps": gaps,
        "citation_search": searches,
        "email": "draft written; not sent",
        "github_release": "not created; scripts/github_release.sh is the one command, and this environment cannot open GitHub Releases",
        "zenodo": "DOI not minted. Alex enables the GitHub integration once, then publishes a Release.",
        "corrections": [
            "CCNY 4.0 is not a license. Text is CC BY 4.0.",
            "Palomar is the Lean Challenge/Solution format in this repo, not PhilPapers.",
        ],
    }
    _write(out / "release-report.json", json.dumps(report, indent=2) + "\n")
    return report


def _write_doi(doi: str) -> None:
    for rel in ("CITATION.cff", "NOTICE", "paper/main.tex", "docs/HOW_TO_CITE.md", "docs/how-to-cite.bib", "llms.txt", "site/index.html"):
        path = ROOT / rel
        if path.exists() and DOI_PENDING in path.read_text():
            path.write_text(path.read_text().replace(DOI_PENDING, doi))
    zpath = ROOT / ".zenodo.json"
    if zpath.exists():
        meta = json.loads(zpath.read_text())
        ids = meta.setdefault("related_identifiers", [])
        if not any(row.get("identifier") == doi for row in ids):
            ids.append({"identifier": doi, "relation": "isIdenticalTo", "scheme": "doi"})
        zpath.write_text(json.dumps(meta, indent=2) + "\n")


def _write_submit_packages(doi: str) -> None:
    root = ROOT / "dist" / "submit"
    blurb = textwrap.dedent(f"""\
        Ready-to-submit package. Nothing here has been uploaded.

        Title: HumanLean
        Author: {LEGAL_NAME}
        ORCID: {ORCID}
        DOI: {doi}
        Repository: {REPO}
        License: code Apache-2.0; text CC BY 4.0
        PDF: paper/build/main.pdf after `python3 -m humanlean release <claim>`

        Do not describe the Collatz cycle bounds as a proof of the Collatz conjecture.
        """)
    for name in ("arxiv", "osf", "techrxiv", "hal", "ssrn", "openreview", "pci", "tdcommons", "huggingface"):
        folder = root / name
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "README.txt").write_text(blurb + f"\nVenue folder: {name}. Alex submits this himself.\n")
    (root / "huggingface" / "README.md").write_text(
        "---\nlicense: apache-2.0\n---\n\n"
        f"# HumanLean\n\n{LEGAL_NAME}, ORCID {ORCID}.\n\n"
        "No model weights. This card is a template, not a Hugging Face upload.\n"
    )


def write_static_pipeline_doc() -> None:
    _write(ROOT / "docs" / "PUBLISHING_PIPELINE.md", render_pipeline_md())


def bump_patch() -> str:
    path = ROOT / "VERSION"
    current = path.read_text().strip()
    major, minor, patch = current.split(".")
    new = f"{major}.{minor}.{int(patch) + 1}"
    path.write_text(new + "\n")
    for rel in ("CITATION.cff", ".zenodo.json"):
        file = ROOT / rel
        if file.exists():
            file.write_text(file.read_text().replace(current, new, 1))
    return new


def claim_ids() -> list[str]:
    root = ROOT / "claims"
    return sorted(p.name for p in root.iterdir() if (p / "claim.json").exists())


def ci_release() -> dict:
    """Bump the patch version, release every claim, stamp, and mint a DOI only with a token.

    Called from GitHub Actions. A missing token skips DOI and does not fail.
    """
    from .provenance import stamp, write_manifest
    from .zenodo_api import finish, prereserve

    version = bump_patch()
    reserved = prereserve()
    use_doi = ""
    if reserved.get("status") == "prereserved" and not reserved.get("sandbox") and reserved.get("doi"):
        use_doi = str(reserved["doi"])
    reports = []
    for claim_id in claim_ids():
        reports.append(release(claim_id, doi=use_doi or DOI_PENDING, network=True))
    bundles = sorted((ROOT / "dist" / "releases").glob("*/bundle.tar.gz"))
    zenodo = finish(reserved, bundles)
    if zenodo.get("status") != "published" and use_doi:
        for claim_id in claim_ids():
            release(claim_id, doi=DOI_PENDING, network=False)
        zenodo["doi_reverted"] = True
    summary = {
        "version": version,
        "claims": [row.get("claim") for row in reports],
        "zenodo": {k: v for k, v in zenodo.items() if k not in {"body", "bucket"}},
        "doi_written": zenodo.get("status") == "published",
    }
    _write(ROOT / "dist" / "ci-release.json", json.dumps(summary, indent=2) + "\n")
    write_manifest()
    write_manifest()
    summary["stamps"] = stamp()
    return summary
