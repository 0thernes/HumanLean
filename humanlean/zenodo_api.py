# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Alexander Stephen Donahue

"""Zenodo deposition. Production is used only when ZENODO_TOKEN is set.

A sandbox token never writes its DOI into CITATION.cff. Tokens are not logged.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path

from .util import ROOT


def _host(sandbox: bool) -> str:
    return "https://sandbox.zenodo.org" if sandbox else "https://zenodo.org"


def _request(url: str, token: str, method: str = "GET", data: bytes | None = None, content_type: str | None = None) -> tuple[int, bytes]:
    headers = {
        "Authorization": f"Bearer {token}",
        "User-Agent": "HumanLean/0.2.0",
    }
    if content_type:
        headers["Content-Type"] = content_type
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()


def _metadata() -> dict:
    path = ROOT / ".zenodo.json"
    if path.exists():
        meta = json.loads(path.read_text())
        meta.pop("related_identifiers", None)
        return meta
    return {
        "title": "HumanLean",
        "upload_type": "software",
        "description": "HumanLean release. The Collatz bounds are not a proof of the Collatz conjecture.",
        "creators": [{"name": "Donahue, Alexander Stephen", "orcid": "0009-0006-8168-9648"}],
        "license": "Apache-2.0",
        "access_right": "open",
    }


def _create(token: str, sandbox: bool) -> dict:
    status, raw = _request(
        _host(sandbox) + "/api/deposit/depositions",
        token,
        method="POST",
        data=json.dumps({"metadata": _metadata()}).encode(),
        content_type="application/json",
    )
    if status not in (200, 201):
        return {"ok": False, "http": status, "body": raw.decode("utf-8", "replace")[:500]}
    body = json.loads(raw.decode())
    reserved = ((body.get("metadata") or {}).get("prereserve_doi") or {})
    return {
        "ok": True,
        "id": body.get("id"),
        "doi": reserved.get("doi"),
        "bucket": (body.get("links") or {}).get("bucket"),
        "sandbox": sandbox,
    }


def _upload(token: str, created: dict, files: list[Path]) -> dict:
    bucket = created.get("bucket")
    if not bucket:
        return {"ok": False, "detail": "deposition has no bucket link"}
    uploaded = []
    for path in files:
        status, raw = _request(
            bucket.rstrip("/") + "/" + path.name,
            token,
            method="PUT",
            data=path.read_bytes(),
            content_type="application/octet-stream",
        )
        uploaded.append({"file": path.name, "http": status, "ok": status in (200, 201)})
        if status not in (200, 201):
            return {"ok": False, "uploaded": uploaded, "body": raw.decode("utf-8", "replace")[:300]}
    return {"ok": True, "uploaded": uploaded}


def _publish(token: str, sandbox: bool, deposition_id: int) -> dict:
    status, raw = _request(
        f"{_host(sandbox)}/api/deposit/depositions/{deposition_id}/actions/publish",
        token,
        method="POST",
        data=b"",
        content_type="application/json",
    )
    text = raw.decode("utf-8", "replace")[:500]
    if status not in (200, 201, 202):
        return {"ok": False, "http": status, "body": text}
    try:
        body = json.loads(raw.decode())
        doi = ((body.get("metadata") or {}).get("prereserve_doi") or {}).get("doi") or (body.get("doi") or "")
    except json.JSONDecodeError:
        doi = ""
    return {"ok": True, "http": status, "doi": doi.replace("https://doi.org/", "")}


def prereserve() -> dict:
    """Reserve a DOI without publishing. Production only when ZENODO_TOKEN is set."""
    token = os.environ.get("ZENODO_TOKEN", "").strip()
    sandbox_token = os.environ.get("ZENODO_SANDBOX_TOKEN", "").strip()
    if token:
        created = _create(token, sandbox=False)
        if not created.get("ok"):
            return {"status": "skipped", "detail": "ZENODO_TOKEN is set but the deposition was not created. No DOI written.", "http": created.get("http")}
        created["status"] = "prereserved"
        return created
    if sandbox_token:
        created = _create(sandbox_token, sandbox=True)
        if not created.get("ok"):
            return {"status": "sandbox-skipped", "detail": "Sandbox deposition was not created.", "http": created.get("http")}
        created["status"] = "prereserved"
        created["sandbox"] = True
        return created
    return {"status": "skipped", "detail": "No ZENODO_TOKEN and no ZENODO_SANDBOX_TOKEN. DOI not minted."}


def finish(reserved: dict, files: list[Path]) -> dict:
    """Upload and publish a prereserved deposition. Sandbox DOIs are not for CITATION.cff."""
    if reserved.get("status") != "prereserved":
        return reserved
    sandbox = bool(reserved.get("sandbox"))
    token = os.environ.get("ZENODO_SANDBOX_TOKEN" if sandbox else "ZENODO_TOKEN", "").strip()
    uploaded = _upload(token, reserved, files)
    if not uploaded.get("ok"):
        return {"status": "skipped", "detail": "Upload failed. Nothing was published.", "sandbox": sandbox, "id": reserved.get("id")}
    published = _publish(token, sandbox, int(reserved["id"]))
    if not published.get("ok"):
        return {"status": "skipped", "detail": "Publish failed. No production DOI is claimed.", "sandbox": sandbox, "id": reserved.get("id"), "http": published.get("http")}
    doi = published.get("doi") or reserved.get("doi")
    if sandbox:
        record = {"status": "sandbox-published", "sandbox_doi": doi, "id": reserved.get("id"), "note": "Not written into CITATION.cff."}
        (ROOT / "dist").mkdir(exist_ok=True)
        (ROOT / "dist" / "zenodo-sandbox.json").write_text(json.dumps(record, indent=2) + "\n")
        return record
    return {"status": "published", "doi": doi, "id": reserved.get("id"), "sandbox": False}


def deposit_release(files: list[Path]) -> dict:
    """Publish on production if ZENODO_TOKEN is set. Sandbox is a dry run and does not count as the project DOI."""
    token = os.environ.get("ZENODO_TOKEN", "").strip()
    sandbox_token = os.environ.get("ZENODO_SANDBOX_TOKEN", "").strip()
    if token:
        created = _create(token, sandbox=False)
        if not created.get("ok"):
            return {"status": "skipped", "detail": "ZENODO_TOKEN was set but creating the deposition failed. No DOI written.", "http": created.get("http"), "body": created.get("body")}
        uploaded = _upload(token, created, files)
        if not uploaded.get("ok"):
            return {"status": "skipped", "detail": "Upload failed. Deposition was not published. No DOI written.", "id": created.get("id")}
        published = _publish(token, False, int(created["id"]))
        if not published.get("ok"):
            return {"status": "skipped", "detail": "Publish failed. No DOI written into the citation files.", "id": created.get("id"), "http": published.get("http")}
        doi = published.get("doi") or created.get("doi")
        return {"status": "published", "doi": doi, "id": created.get("id"), "sandbox": False}
    if sandbox_token:
        created = _create(sandbox_token, sandbox=True)
        if not created.get("ok"):
            return {"status": "sandbox-skipped", "detail": "Sandbox deposition was not created.", "http": created.get("http")}
        uploaded = _upload(sandbox_token, created, files)
        published = _publish(sandbox_token, True, int(created["id"])) if uploaded.get("ok") else {"ok": False}
        record = {
            "status": "sandbox-published" if published.get("ok") else "sandbox-skipped",
            "sandbox_doi": published.get("doi") or created.get("doi"),
            "id": created.get("id"),
            "note": "Sandbox DOI is not the project DOI and is not written into CITATION.cff.",
        }
        (ROOT / "dist").mkdir(exist_ok=True)
        (ROOT / "dist" / "zenodo-sandbox.json").write_text(json.dumps(record, indent=2) + "\n")
        return record
    return {
        "status": "skipped",
        "detail": "No ZENODO_TOKEN and no ZENODO_SANDBOX_TOKEN. DOI not minted. A GitHub Release can still trigger Zenodo if the repository is enabled there.",
    }
