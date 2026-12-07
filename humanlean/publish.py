# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Alexander Stephen Donahue

"""Publishing pipeline statuses for layers 1–16 of Alex's provenance note.

The note is docs/source/ALEX_PROVENANCE_PUBLISHING.txt. Its advice is
agent-asserted except where this module records a correction.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import urllib.error
import urllib.parse
import urllib.request

SOURCE = "docs/source/ALEX_PROVENANCE_PUBLISHING.txt"
SOURCE_SHA256 = "91ec83c2e2717354292502fd2f47dad56b865542d0cdb2519e77e05d873aaa2e"
ORCID = "https://orcid.org/0009-0006-8168-9648"
LEGAL_NAME = "Alexander Stephen Donahue"
REPO = "https://github.com/0thernes/HumanLean"
DOI_PENDING = "10.5281/zenodo.PENDING"

# status is one of: automated, automated-after-one-time-setup, requires-Alex, optional, N/A
LAYERS = [
    ("1.1", 1, "Identity-bound Git commit signing (SSH or GPG)", "optional",
     "GitHub already marks the commits pushed by this token as Verified. A personal GPG key, SSH key, or YubiKey is not required."),
    ("1.2", 1, "List the signing-key fingerprint on ORCID, Keybase, and GitHub", "optional",
     "Keybase and a personal signing-key advertisement are optional. They are not part of the release."),
    ("1.3", 1, "OpenTimestamps over the manifest and the release bundle", "automated",
     "humanlean release posts the SHA-256 digest to the public OpenTimestamps calendars. A missing calendar stays pending, not verified."),
    ("1.4", 1, "RFC 3161 timestamp, DigiCert then FreeTSA", "automated",
     "DigiCert is tried first. FreeTSA is the fallback. On 2026-12-07 FreeTSA returned a 55-byte body starting 'Error during serial number', so a FreeTSA token is not claimed. A token is claimed only after the local digest check says verified."),
    ("1.5", 1, "IPFS CID of the release bundle", "automated",
     "The CID is computed locally from the bundle bytes. Pinning to a service needs a token and is not done."),
    ("1.6", 1, "Arweave permanent storage", "optional",
     "Arweave needs a funded wallet. It is not part of the release."),
    ("2.1", 2, "arXiv submission", "optional",
     "When you want, not required. The package is dist/submit/arxiv/. Nothing is uploaded. Endorsement is a human step at https://arxiv.org/submit."),
    ("2.2", 2, "viXra", "optional",
     "When you want, not required. Not treated as equivalent to arXiv, and nothing is uploaded."),
    ("2.3", 2, "OSF Preprints", "optional",
     "When you want, not required. dist/submit/osf/. Nothing is uploaded."),
    ("2.4", 2, "TechRxiv (IEEE)", "optional",
     "When you want, not required. dist/submit/techrxiv/. Nothing is uploaded."),
    ("2.5", 2, "HAL", "optional",
     "When you want, not required. dist/submit/hal/. The note's claim that HAL syncs to Software Heritage is agent-asserted."),
    ("2.6", 2, "Hugging Face Papers", "optional",
     "When you want, not required. No weights are in this repo. dist/submit/huggingface/ is a card template, not an upload."),
    ("2.7", 2, "SSRN", "optional",
     "When you want, not required. dist/submit/ssrn/. Nothing is uploaded."),
    ("2.8", 2, "OpenReview", "optional",
     "When you want, not required. dist/submit/openreview/. Nothing is submitted."),
    ("3.1", 3, "CITATION.cff", "automated",
     "Root CITATION.cff. The DOI field stays pending until humanlean release --doi rewrites it."),
    ("3.2", 3, ".zenodo.json", "automated",
     "Creators, ORCID, CC-BY-4.0 for the text and Apache-2.0 for the code, and related_identifiers. Zenodo will not read it until a GitHub Release exists."),
    ("3.3", 3, "codemeta.json", "automated",
     "Written at the repo root for Software Heritage and software citation."),
    ("3.4", 3, "PDF XMP via hyperxmp", "automated",
     "paper/main.tex loads hyperxmp. The release command runs pdflatex when it is installed."),
    ("3.5", 3, "ORCID auto-update from DataCite", "requires-Alex",
     "The switch is in his ORCID account settings. It cannot be flipped from this repo."),
    ("3.6", 3, "Semantic Scholar author claim", "optional",
     "The public API is queried and gaps are reported. Claiming the author page is optional, not part of the release."),
    ("3.7", 3, "OpenAlex ORCID link check", "automated",
     "A public OpenAlex read by ORCID. A miss is reported as a gap, not as a failure of the claim."),
    ("3.8", 3, "Wikidata item for a coined term", "optional",
     "No coined method name is asserted. A Wikidata item is not required."),
    ("4.1", 4, "CC BY 4.0 for text and docs, spelled exactly", "automated",
     "docs/LICENSE. The string is CC BY 4.0. CCNY 4.0 is not a license and is not used."),
    ("4.2", 4, "Apache-2.0 for code", "automated",
     "LICENSE is the Apache License 2.0. Vendored Collatz files keep their own MIT notices."),
    ("4.3", 4, "Defensive publication as prior art", "automated-after-one-time-setup",
     "The paper states the method and the bounds. Whether that meets USPTO or EPO enablement is a legal question this repo does not decide. The note's legal sentences are agent-asserted."),
    ("4.4", 4, "Patent grace-period caveat", "N/A",
     "No patent is being filed. The note's advice is recorded, not acted on."),
    ("4.5", 4, "Page-1 How to cite", "automated",
     "The LaTeX page-1 box, docs/HOW_TO_CITE.md, and docs/how-to-cite.bib."),
    ("5.1", 5, "LaTeX article, no conference logos", "automated",
     "paper/main.tex is the standard article class. It does not load a conference style."),
    ("5.2", 5, "One-command rebuild", "automated",
     "scripts/rebuild.sh and the Dockerfile. An OCI digest is not produced in this environment."),
    ("5.3", 5, "Lean 4 proof artifacts", "automated",
     "The certificates and the vendored Collatz development are the artifact. They are not a proof of Collatz."),
    ("5.4", 5, "Affiliation line", "automated",
     "Independent Researcher, as in CITATION.cff and the PDF. The email on the public GitHub profile is 0_0@0thernes.art."),
    ("6.1", 6, "Coined-term fingerprint", "N/A",
     "These claims do not coin a method name. The Collatz bounds use ordinary mathematical language."),
    ("6.2", 6, "PDF/A-2b", "automated",
     "After pdflatex, Ghostscript tries PDF/A-2b. If that conversion fails, the report says so and the hyperxmp PDF is what remains."),
    ("6.3", 6, "Running footer with name, ORCID, and DOI", "automated",
     "fancyhdr in paper/main.tex. The DOI is the pending placeholder until a real one is written back."),
    ("6.4", 6, "Do not block AI crawlers; HTML mirror with ScholarlyArticle JSON-LD", "automated",
     "site/index.html is the mirror. robots.txt allows the paths. GitHub Pages still has to be switched on for the public URL."),
    ("6.5", 6, "GitHub Pages", "automated",
     "The push workflow calls the Pages API and deploys site/. If GitHub refuses, the one remaining click is https://github.com/0thernes/HumanLean/settings/pages . A deployment is not claimed until that run says it deployed."),
    ("7.1", 7, "in-toto / SLSA provenance attestation", "automated",
     "The push workflow runs actions/attest-build-provenance on the bundle archives. An attestation exists only after that step succeeds on GitHub."),
    ("7.2", 7, "Sigstore/cosign keyless signing", "automated",
     "The same workflow runs cosign sign-blob with GitHub OIDC. A signature exists only after that step succeeds. No local key is used."),
    ("7.3", 7, "Merkle tree for large weights", "N/A",
     "This repository has no model weights and no multi-gigabyte dataset."),
    ("7.4", 7, "SWHID with origin, visit, anchor, and lines", "automated",
     "The release writes a contextual identifier whose anchor is the git commit. It is labeled a candidate until Software Heritage returns a visit. A git SHA is not an archive confirmation."),
    ("8.1", 8, "Enabling appendix", "automated",
     "The paper states the hypotheses, the commands, and the open gaps. It does not claim patent enablement."),
    ("8.2", 8, "TDCommons or IP.com", "optional",
     "When you want, not required. dist/submit/tdcommons/ is a summary. Nothing is submitted."),
    ("8.3", 8, "Internet Archive Wayback Save Page Now", "automated",
     "If IA_S3_ACCESS and IA_S3_SECRET are set, the workflow uses authenticated Save Page Now. If they are absent, that call is skipped. Anonymous Save Page Now returned HTTP 401 on 2026-12-07 and is not retried. archive.today is tried only as a no-account request, and a capture is claimed only if a snapshot URL comes back."),
    ("8.4", 8, "Perma.cc", "optional",
     "Perma.cc needs an account. It is not part of the release."),
    ("9.1", 9, "PCI (Peer Community In)", "optional",
     "When you want, not required. dist/submit/pci/. Nothing is submitted."),
    ("9.2", 9, "PREreview", "optional",
     "When you want, not required. Not contacted."),
    ("9.3", 9, "Qeios", "optional",
     "When you want, not required. Not contacted."),
    ("9.4", 9, "ScienceOpen", "optional",
     "When you want, not required. Not contacted."),
    ("9.5", 9, "External leaderboards (FrontierMath and others)", "N/A",
     "HumanLean is not a benchmark submission. The note's list is not a claim that those boards accept this work."),
    ("10.1", 10, "Persistent account email", "optional",
     "ORCID and GitHub recovery addresses are not changed from here."),
    ("10.2", 10, "LOCKSS / CLOCKSS membership", "N/A",
     "Those are archive networks a publisher joins. Zenodo's own retention is not something this repo enrolls in."),
    ("10.3", 10, "Software Heritage Save Code Now", "automated",
     "Save request 2736709 returned snapshot swh:1:snp:9250bf154b9bdc0608bff87a8c2d591b83fbf492. Its main branch target is revision 4941ec1c4503bfddfd996fb45a61999b1ac677f9. Commits after that revision are not in this snapshot."),
    ("11.1", 11, "YubiKey or other hardware signing key", "optional",
     "Not required. GitHub's verified commits are the signature on this pipeline."),
    ("11.2", 11, "did:web document", "optional",
     "docs/identity/did.json is a template. It is not hosted and not required."),
    ("11.3", 11, "DNSSEC and a DNS TXT record for the ORCID", "optional",
     "docs/identity/dns-txt.txt is text only. Publishing DNS is not required."),
    ("12.1", 12, "Nix flake or OCI image digest", "automated-after-one-time-setup",
     "The Dockerfile pins leanprover/lean4:v4.35.0. No image was built here, so no sha256 digest is claimed. A Nix flake is not in this revision."),
    ("12.2", 12, "Code Ocean, Whole Tale, or ReproZip capsule", "optional",
     "Not required. No capsule is built."),
    ("12.3", 12, "safetensors metadata", "N/A",
     "No neural-network weights are shipped."),
    ("13.1", 13, "related_identifiers across paper, code, and data DOIs", "automated",
     ".zenodo.json links the GitHub repository and the ORCID. Paper and data DOIs are pending, so those links are omitted rather than invented."),
    ("13.2", 13, "CiteSeerX and DBLP listing", "optional",
     "Those indexes harvest from publishers. Nothing is submitted, and a listing is not required."),
    ("13.3", 13, "Crossref Event Data", "automated",
     "There is no Crossref DOI for this work yet. The check reports that gap. Event Data is not asserted."),
    ("13.4", 13, "Hugging Face dataset card", "N/A",
     "No dataset and no model. The card template is in dist/submit/huggingface/ for a later artifact."),
    ("13.5", 13, "Croissant JSON-LD", "N/A",
     "Croissant describes ML datasets. These claims are not datasets. docs/croissant.template.jsonld is the unused shape."),
    ("14.1", 14, "Citation and name alerts", "automated",
     "humanlean citations queries OpenAlex, Semantic Scholar, arXiv, and GitHub code search. It records hits and gaps. It does not email anyone."),
    ("14.2", 14, "NOTICE file carried by Apache-2.0", "automated",
     "NOTICE has the legal name, ORCID, title, and the pending DOI."),
    ("14.3", 14, "Missing-citation email", "automated",
     "humanlean release writes a draft under dist/drafts/. It is never sent."),
    ("15.1", 15, "ROR identifier for a lab", "optional",
     "Not required. No ROR application is filed."),
    ("15.2", 15, "Zenodo Community", "optional",
     "Not required. docs/identity/ror-zenodo-community.md is a paste he can ignore."),
    ("15.3", 15, "Compute-grant applications", "optional",
     "Not required. No grant form is started."),
    ("15.4", 15, "GitHub Release that Zenodo's integration watches", "automated",
     "The push workflow creates the Release with GITHUB_TOKEN and tags vX.Y.Z from VERSION, bumping the patch. A DOI is minted by Zenodo only if the repo is enabled there, or if ZENODO_TOKEN is set and the API publish call succeeds. Neither is claimed before that."),
    ("15.5", 15, "Write a minted DOI back and re-stamp", "automated",
     "If ZENODO_TOKEN is present, the workflow publishes the deposition and writes the returned DOI into CITATION.cff, NOTICE, and the paper footer, then stamps again. If the token is absent, this step is skipped and the DOI stays the pending placeholder. A sandbox token, if present, is used only for a sandbox deposition and is not written into CITATION.cff."),
    ("16.1", 16, "IPOPHL and a Philippines-specific filing", "N/A",
     "The note conditions this on publishing from the Philippines. The GitHub profile for 0thernes lists location SF. That is not a tax-residence finding. No Philippines filing is prepared."),
    ("16.2", 16, "Berne Convention copyright arising on fixation", "N/A",
     "The note states a legal conclusion. This repository does not give legal advice and does not register a copyright."),
    ("16.3", 16, "Match legal name across ORCID and payout accounts", "optional",
     "Bank and KYC records are outside this repo. The name in NOTICE and CITATION.cff is Alexander Stephen Donahue."),
    ("C.1", 0, "CCNY 4.0", "N/A",
     "Not a license. The note tells the reader to avoid that spelling. The text license is CC BY 4.0."),
    ("C.2", 0, "Palomar as PhilPapers or PhilArchive", "N/A",
     "That guess is wrong. Palomar here is the Lean Challenge/Solution comparator format: PalomarChallenge.lean, PalomarSolution.lean, and comparator.json. PhilPapers is a different site and is not linked."),
]


def render_pipeline_md() -> str:
    lines = [
        "# Publishing pipeline",
        "",
        f"Source note: `{SOURCE}`, sha256 `{SOURCE_SHA256}`, stored byte-for-byte. "
        "Sentences in that note are agent-asserted unless a row below says they were checked. "
        "Two guesses in it are rejected: there is no license named CCNY 4.0, and Palomar is not PhilPapers.",
        "",
        "Statuses: `automated` (the push workflow does it), "
        "`automated-after-one-time-setup` (one switch, then every later push does it), "
        "`requires-Alex` (only the ORCID toggle remains in this class), "
        "`optional` (not required), "
        "`N/A` (does not apply, or the note was wrong).",
        "",
        "Nothing in this pipeline submits a paper, sends email, creates an account, or mints a DOI unless ZENODO_TOKEN is set.",
        "",
        "| Id | Layer | Item | Status | Why |",
        "| --- | --- | --- | --- | --- |",
    ]
    for eid, layer, item, status, why in LAYERS:
        lines.append(f"| {eid} | {layer} | {item} | {status} | {why} |")
    lines.append("")
    lines.append("## Required")
    lines.append("")
    lines.append("- Zenodo, one of the two, not both: enable https://zenodo.org/account/settings/github/ or add a `ZENODO_TOKEN` Actions secret. A DOI is claimed only after Zenodo returns one.")
    lines.append("- GitHub Pages, only if the workflow's Pages API call fails: https://github.com/0thernes/HumanLean/settings/pages")
    lines.append("- ORCID auto-update, one toggle: https://orcid.org/account")
    lines.append("")
    lines.append("## When you want, not required")
    lines.append("")
    lines.append("Preprint and review uploads stay in `dist/submit/`. Nothing there is sent.")
    lines.append("")
    lines.append("## Optional hardening, not required")
    lines.append("")
    for _eid, _layer, item, status, why in LAYERS:
        if status == "optional":
            lines.append(f"- {item}. {why}")
    lines.append("")
    return "\n".join(lines) + "\n"


def ipfs_cid_v1(data: bytes) -> str:
    """CIDv1, raw codec, sha2-256, base32 multibase. No network and no pinning."""
    digest = hashlib.sha256(data).digest()
    multihash = bytes([0x12, 0x20]) + digest
    cid = bytes([0x01, 0x55]) + multihash
    encoded = base64.b32encode(cid).decode("ascii").lower().rstrip("=")
    return "b" + encoded


def _get(url: str, timeout: int = 30, data: bytes | None = None) -> tuple[int, str]:
    req = urllib.request.Request(
        url,
        data=data,
        headers={"User-Agent": "HumanLean/0.2.0 (mailto:0_0@0thernes.art)", "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")[:4000]
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")[:2000]
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return 0, str(exc)


def indexing_gaps(doi: str = DOI_PENDING) -> list[dict]:
    """Read-only checks. A miss is a gap, not a claim that the work is absent forever."""
    gaps = []
    if doi == DOI_PENDING or "PENDING" in doi:
        gaps.append({"service": "DataCite", "status": "gap", "detail": "No DOI has been minted, so there is nothing to resolve."})
        gaps.append({"service": "OpenAlex work", "status": "gap", "detail": "No DOI to look up."})
        gaps.append({"service": "Semantic Scholar", "status": "gap", "detail": "No DOI to look up."})
        gaps.append({"service": "Crossref Event Data", "status": "gap", "detail": "No Crossref DOI."})
    else:
        for name, url in (
            ("DataCite", f"https://api.datacite.org/dois/{urllib.parse.quote(doi)}"),
            ("OpenAlex work", f"https://api.openalex.org/works/https://doi.org/{urllib.parse.quote(doi)}"),
            ("Semantic Scholar", f"https://api.semanticscholar.org/graph/v1/paper/DOI:{urllib.parse.quote(doi)}?fields=title,authors"),
        ):
            status, body = _get(url)
            gaps.append({
                "service": name,
                "status": "found" if status == 200 else "gap",
                "http": status,
                "detail": body[:300],
            })
    status, body = _get("https://api.openalex.org/authors/https://orcid.org/0009-0006-8168-9648")
    gaps.append({
        "service": "OpenAlex author by ORCID",
        "status": "found" if status == 200 and '"id"' in body else "gap",
        "http": status,
        "detail": body[:300],
    })
    return gaps


def citation_search() -> list[dict]:
    """Public searches. Results are not assertions that a citation exists or does not."""
    rows = []
    q = urllib.parse.quote("HumanLean Donahue")
    status, body = _get(f"https://api.openalex.org/works?search={q}&per-page=5")
    rows.append({"service": "OpenAlex search", "http": status, "excerpt": body[:500]})
    status, body = _get(
        "https://api.semanticscholar.org/graph/v1/paper/search?query=HumanLean%20Donahue&limit=5&fields=title,year"
    )
    rows.append({"service": "Semantic Scholar search", "http": status, "excerpt": body[:500]})
    status, body = _get("http://export.arxiv.org/api/query?search_query=all:HumanLean+AND+au:Donahue&max_results=3")
    rows.append({"service": "arXiv API", "http": status, "excerpt": body[:500]})
    status, body = _get("https://api.github.com/search/code?q=HumanLean+Donahue+org:0thernes")
    rows.append({"service": "GitHub code search", "http": status, "excerpt": body[:500]})
    return rows


def wayback_save(url: str) -> dict:
    """Authenticated Save Page Now only when both IA secrets are set. Otherwise skip.

    archive.today is attempted with no account. A snapshot is claimed only when the
    response contains an archive URL.
    """
    access = os.environ.get("IA_S3_ACCESS", "").strip()
    secret = os.environ.get("IA_S3_SECRET", "").strip()
    result: dict = {"requested": url}
    if access and secret:
        data = urllib.parse.urlencode({"url": url}).encode()
        req = urllib.request.Request(
            "https://web.archive.org/save",
            data=data,
            headers={
                "Accept": "application/json",
                "Authorization": f"LOW {access}:{secret}",
                "Content-Type": "application/x-www-form-urlencoded",
                "User-Agent": "HumanLean/0.2.0",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                body = resp.read().decode("utf-8", "replace")[:1500]
                result["wayback"] = {"http": resp.status, "excerpt": body, "status": "submitted" if resp.status in (200, 302) else "pending"}
        except urllib.error.HTTPError as exc:
            result["wayback"] = {"http": exc.code, "excerpt": exc.read().decode("utf-8", "replace")[:500], "status": "pending"}
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            result["wayback"] = {"status": "pending", "detail": str(exc)}
    else:
        result["wayback"] = {
            "status": "skipped",
            "detail": "IA_S3_ACCESS and IA_S3_SECRET are not set. Anonymous Save Page Now is not called.",
        }
    result["archive_today"] = _archive_today(url)
    return result


def _archive_today(url: str) -> dict:
    endpoint = "https://archive.ph/submit/?url=" + urllib.parse.quote(url, safe="")
    status, body = _get(endpoint, timeout=20)
    import re
    snapshot = re.search(r"https://archive\.(?:ph|today|is)/[0-9]{4,}", body)
    return {
        "http": status,
        "status": "submitted" if snapshot else "pending",
        "snapshot": snapshot.group(0) if snapshot else None,
        "detail": "A capture is claimed only when the body contains a dated archive.ph snapshot URL. The site homepage does not count.",
        "excerpt": body[:240],
    }


def missing_citation_draft(claim_id: str, doi: str = DOI_PENDING) -> str:
    return "\n".join([
        "DRAFT. Do not send this file. humanlean does not send email.",
        "",
        "To: <first author and corresponding author>",
        "Subject: Citation for the HumanLean " + claim_id + " bound",
        "",
        "Hello,",
        "",
        "I read the preprint. The cycle-bound argument overlaps work archived at",
        f"{REPO} under the name {LEGAL_NAME}, ORCID {ORCID}.",
        f"The DOI, once minted, will replace {doi}. BibTeX is in docs/how-to-cite.bib.",
        "If the overlap is real, please add that reference in the next version.",
        "",
        LEGAL_NAME,
        ORCID,
        "",
        "This draft is a file. It was not sent.",
        "",
    ])
