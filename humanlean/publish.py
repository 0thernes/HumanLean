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
import urllib.error
import urllib.parse
import urllib.request

SOURCE = "docs/source/ALEX_PROVENANCE_PUBLISHING.txt"
SOURCE_SHA256 = "91ec83c2e2717354292502fd2f47dad56b865542d0cdb2519e77e05d873aaa2e"
ORCID = "https://orcid.org/0009-0006-8168-9648"
LEGAL_NAME = "Alexander Stephen Donahue"
REPO = "https://github.com/0thernes/HumanLean"
DOI_PENDING = "10.5281/zenodo.PENDING"

# status is one of: automated, automated-after-one-time-setup, requires-Alex, N/A
LAYERS = [
    ("1.1", 1, "Identity-bound Git commit signing (SSH or GPG)", "requires-Alex",
     "No signing key is in this environment. Hardware and software keys stay on Alex's machine. scripts/sign-if-key.sh signs only when a key is already available."),
    ("1.2", 1, "List the signing-key fingerprint on ORCID, Keybase, and GitHub", "requires-Alex",
     "Those profiles are his accounts. The fingerprint file is a template until he creates the key."),
    ("1.3", 1, "OpenTimestamps over the manifest and the release bundle", "automated",
     "humanlean release posts the SHA-256 digest to the public OpenTimestamps calendars. A missing calendar stays pending, not verified."),
    ("1.4", 1, "RFC 3161 timestamp via FreeTSA", "automated",
     "The release requests a FreeTSA token and falls back to DigiCert if that body is missing or shorter than 128 bytes. On the v0.2.0 run FreeTSA returned 55 bytes beginning 'Error during serial number'. DigiCert issued the token that was kept. Local digest match is checked. A full PKI chain check is not claimed."),
    ("1.5", 1, "IPFS CID of the release bundle", "automated",
     "The CID is computed locally from the bundle bytes. Pinning to a service needs a token and is not done."),
    ("1.6", 1, "Arweave permanent storage", "requires-Alex",
     "Arweave needs a funded wallet. No wallet is created here."),
    ("2.1", 2, "arXiv submission", "requires-Alex",
     "First-time submission needs his endorsement and his click on arxiv.org. dist/submit/arxiv/ is the tarball and the checklist, not an upload."),
    ("2.2", 2, "viXra", "requires-Alex",
     "Not submitted. A folder is not generated: viXra is not treated as equivalent to arXiv."),
    ("2.3", 2, "OSF Preprints", "requires-Alex",
     "Account and submission are his. dist/submit/osf/ holds the README and the PDF path."),
    ("2.4", 2, "TechRxiv (IEEE)", "requires-Alex",
     "IEEE login and submission are his. dist/submit/techrxiv/ is the package."),
    ("2.5", 2, "HAL", "requires-Alex",
     "HAL account and deposit are his. dist/submit/hal/ is the package. The note's claim that HAL syncs to Software Heritage is agent-asserted."),
    ("2.6", 2, "Hugging Face Papers", "requires-Alex",
     "Linking a paper on Hugging Face is his account. No weights are in this repo. dist/submit/huggingface/ is a card template."),
    ("2.7", 2, "SSRN", "requires-Alex",
     "SSRN account and submission are his. dist/submit/ssrn/ is the package."),
    ("2.8", 2, "OpenReview", "requires-Alex",
     "A workshop submission is his. dist/submit/openreview/ is the checklist, not a submission."),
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
    ("3.6", 3, "Semantic Scholar author claim", "requires-Alex",
     "Claiming the author page is his login. The release command only queries the public API and reports a gap."),
    ("3.7", 3, "OpenAlex ORCID link check", "automated",
     "A public OpenAlex read by ORCID. A miss is reported as a gap, not as a failure of the claim."),
    ("3.8", 3, "Wikidata item for a coined term", "requires-Alex",
     "Creating a Wikidata item needs his account. No coined method name is asserted for these claims."),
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
    ("6.5", 6, "GitHub Pages", "automated-after-one-time-setup",
     "site/ and .github/workflows/pages.yml are in the repo. Alex turns Pages on, once, from the repository settings."),
    ("7.1", 7, "in-toto / SLSA provenance attestation", "automated-after-one-time-setup",
     ".github/workflows/release-provenance.yml attests the release when GitHub Actions runs on a published Release. No attestation is forged locally."),
    ("7.2", 7, "Sigstore/cosign keyless signing", "automated-after-one-time-setup",
     "The same workflow uses GitHub OIDC. Keyless signing cannot be performed as Alex from this machine."),
    ("7.3", 7, "Merkle tree for large weights", "N/A",
     "This repository has no model weights and no multi-gigabyte dataset."),
    ("7.4", 7, "SWHID with origin, visit, anchor, and lines", "automated",
     "The release writes a contextual identifier whose anchor is the git commit. It is labeled a candidate until Software Heritage returns a visit. A git SHA is not an archive confirmation."),
    ("8.1", 8, "Enabling appendix", "automated",
     "The paper states the hypotheses, the commands, and the open gaps. It does not claim patent enablement."),
    ("8.2", 8, "TDCommons or IP.com", "requires-Alex",
     "Both are accounts. dist/submit/tdcommons/ is a summary he can paste. Nothing is submitted."),
    ("8.3", 8, "Internet Archive Wayback Save Page Now", "requires-Alex",
     "The save endpoint was called and returned HTTP 401: Save Page Now now requires a logged-in Internet Archive account. The request is not retried anonymously. He can capture https://github.com/0thernes/HumanLean while logged in."),
    ("8.4", 8, "Perma.cc", "requires-Alex",
     "Perma.cc requires his account. No capture is requested."),
    ("9.1", 9, "PCI (Peer Community In)", "requires-Alex",
     "A PCI submission is his. dist/submit/pci/ is the checklist."),
    ("9.2", 9, "PREreview", "requires-Alex",
     "Account required. Not contacted."),
    ("9.3", 9, "Qeios", "requires-Alex",
     "Account required. Not contacted."),
    ("9.4", 9, "ScienceOpen", "requires-Alex",
     "Account required. Not contacted."),
    ("9.5", 9, "External leaderboards (FrontierMath and others)", "N/A",
     "HumanLean is not a benchmark submission. The note's list is not a claim that those boards accept this work."),
    ("10.1", 10, "Persistent account email", "requires-Alex",
     "ORCID and GitHub recovery addresses are his. They are not changed from here."),
    ("10.2", 10, "LOCKSS / CLOCKSS membership", "N/A",
     "Those are archive networks a publisher joins. Zenodo's own retention is not something this repo enrolls in."),
    ("10.3", 10, "Software Heritage Save Code Now", "automated",
     "The public save API is called. The response is stored. Ingestion is not claimed until a visit identifier comes back."),
    ("11.1", 11, "YubiKey or other hardware signing key", "requires-Alex",
     "The private key cannot be created or touched from this machine."),
    ("11.2", 11, "did:web document", "automated-after-one-time-setup",
     "docs/identity/did.json is the document. Hosting it at a domain he controls is his step. did:web is not live until then."),
    ("11.3", 11, "DNSSEC and a DNS TXT record for the ORCID", "requires-Alex",
     "docs/identity/dns-txt.txt is the record text. Publishing it at a registrar, and turning on DNSSEC, is his."),
    ("12.1", 12, "Nix flake or OCI image digest", "automated-after-one-time-setup",
     "The Dockerfile pins leanprover/lean4:v4.35.0. No image was built here, so no sha256 digest is claimed. A Nix flake is not in this revision."),
    ("12.2", 12, "Code Ocean, Whole Tale, or ReproZip capsule", "requires-Alex",
     "Code Ocean and Whole Tale are accounts. A ReproZip trace was not recorded."),
    ("12.3", 12, "safetensors metadata", "N/A",
     "No neural-network weights are shipped."),
    ("13.1", 13, "related_identifiers across paper, code, and data DOIs", "automated",
     ".zenodo.json links the GitHub repository and the ORCID. Paper and data DOIs are pending, so those links are omitted rather than invented."),
    ("13.2", 13, "CiteSeerX and DBLP listing", "requires-Alex",
     "Those indexes harvest from publishers. There is no public write API used here, and nothing is submitted."),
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
    ("15.1", 15, "ROR identifier for a lab", "requires-Alex",
     "ROR registration is an application. docs/identity/ror-zenodo-community.md says what he would submit. No application is filed."),
    ("15.2", 15, "Zenodo Community", "requires-Alex",
     "Creating a community is his Zenodo account. The note in that same file is the description he can paste."),
    ("15.3", 15, "Compute-grant applications", "requires-Alex",
     "Grant forms are his. They are not started."),
    ("15.4", 15, "GitHub Release that Zenodo's integration watches", "automated-after-one-time-setup",
     "scripts/github_release.sh is the one command. This environment's GitHub CLI cannot create Releases, so the release object is not opened here. Zenodo will not mint a DOI until Alex also enables the repository in Zenodo, once."),
    ("15.5", 15, "Write a minted DOI back and re-stamp", "automated-after-one-time-setup",
     "humanlean release <claim> --doi 10.5281/zenodo.NNNN updates CITATION.cff, NOTICE, the paper footer, and asks for a new stamp. It does nothing until he passes a real DOI."),
    ("16.1", 16, "IPOPHL and a Philippines-specific filing", "N/A",
     "The note conditions this on publishing from the Philippines. The GitHub profile for 0thernes lists location SF. That is not a tax-residence finding. No Philippines filing is prepared."),
    ("16.2", 16, "Berne Convention copyright arising on fixation", "N/A",
     "The note states a legal conclusion. This repository does not give legal advice and does not register a copyright."),
    ("16.3", 16, "Match legal name across ORCID and payout accounts", "requires-Alex",
     "Bank and KYC records are his. The name used in NOTICE and CITATION.cff is Alexander Stephen Donahue."),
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
        "Statuses: `automated` (this command does it with no account), "
        "`automated-after-one-time-setup` (the files exist; one switch or one command of his remains), "
        "`requires-Alex` (an account, a key, or a legal identity only he can use), "
        "`N/A` (does not apply, or the note was wrong).",
        "",
        "Nothing in this pipeline submits a paper, sends email, creates an account, or mints a DOI.",
        "",
        "| Id | Layer | Item | Status | Why |",
        "| --- | --- | --- | --- | --- |",
    ]
    for eid, layer, item, status, why in LAYERS:
        lines.append(f"| {eid} | {layer} | {item} | {status} | {why} |")
    lines.append("")
    lines.append("## One-time setup that is still his")
    lines.append("")
    seen = set()
    for _eid, _layer, item, status, why in LAYERS:
        if status == "requires-Alex" and item not in seen:
            seen.add(item)
            lines.append(f"- {item}. {why}")
        elif status == "automated-after-one-time-setup" and item not in seen:
            seen.add(item)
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
    endpoint = "https://web.archive.org/save/" + url
    status, body = _get(endpoint, timeout=60)
    return {"requested": url, "http": status, "excerpt": body[:500], "status": "submitted" if status in (200, 302) else "pending"}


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
