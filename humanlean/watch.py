"""Errata and retraction watch. No API keys.

Exit 0 when the live records match the baseline.
Exit 1 when a new erratum, retraction, arXiv version, or Lean release appears.
Exit 2 when a fetch fails. A fetch failure is not reported as a clean watch.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

from .util import ROOT

UA = {"User-Agent": "HumanLean/0.1.0 (mailto:0_0@0thernes.art)"}
RELATION_HITS = {
    "is-erratum-of",
    "has-erratum",
    "is-corrigendum-of",
    "has-corrigendum",
    "is-addendum-of",
    "has-addendum",
    "is-expression-of-concern-of",
    "has-expression-of-concern",
    "is-retraction-of",
    "has-retraction",
    "is-retracted-by",
    "retracts",
}


def _get(url: str, timeout: int = 40) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def crossref_work(doi: str) -> dict:
    data = json.loads(_get(f"https://api.crossref.org/works/{doi}"))
    msg = data["message"]
    relations = sorted((msg.get("relation") or {}).keys())
    updates = msg.get("update-to") or []
    update_types = sorted({(row.get("type") or "") for row in updates})
    return {
        "doi": doi,
        "title": (msg.get("title") or [""])[0],
        "relations": relations,
        "update_types": update_types,
    }


def arxiv_latest(arxiv_id: str) -> dict:
    raw = _get(f"http://export.arxiv.org/api/query?id_list={arxiv_id}")
    root = ET.fromstring(raw)
    ns = {"a": "http://www.w3.org/2005/Atom"}
    entry = root.find("a:entry", ns)
    if entry is None:
        raise RuntimeError(f"no arXiv entry for {arxiv_id}")
    version = (entry.findtext("a:id", default="", namespaces=ns) or "").split("v")[-1]
    return {"arxiv_id": arxiv_id, "latest_version": version}


def lean_latest_release() -> dict:
    data = json.loads(_get("https://api.github.com/repos/leanprover/lean4/releases?per_page=1"))
    if not data:
        raise RuntimeError("no Lean releases")
    return {"tag": data[0]["tag_name"], "published": data[0]["published_at"]}


def snapshot(dois: list[str], arxiv_ids: list[str]) -> dict:
    return {
        "crossref": [crossref_work(doi) for doi in dois],
        "arxiv": [arxiv_latest(aid) for aid in arxiv_ids],
        "lean": lean_latest_release(),
    }


def diff(old: dict, new: dict) -> list[str]:
    hits = []
    old_doi = {row["doi"]: row for row in old.get("crossref", [])}
    for row in new.get("crossref", []):
        prev = old_doi.get(row["doi"], {"relations": [], "update_types": []})
        new_rel = set(row["relations"]) - set(prev.get("relations", []))
        bad_rel = sorted(rel for rel in new_rel if rel in RELATION_HITS or "retract" in rel or "errat" in rel or "concern" in rel)
        new_upd = set(row["update_types"]) - set(prev.get("update_types", []))
        bad_upd = sorted(t for t in new_upd if t and t not in {"correction", "none"})
        # Any newly appeared retraction-like relation or update-to type is a hit,
        # including the first time a baseline is empty and the live record is not.
        if not old_doi and (set(row["relations"]) & RELATION_HITS or row["update_types"]):
            bad_rel = sorted(set(row["relations"]) & RELATION_HITS)
            bad_upd = list(row["update_types"])
        if bad_rel or bad_upd:
            hits.append(f"{row['doi']}: relations {bad_rel or '-'} updates {bad_upd or '-'}")
    old_ax = {row["arxiv_id"]: row for row in old.get("arxiv", [])}
    for row in new.get("arxiv", []):
        prev = old_ax.get(row["arxiv_id"])
        if prev and prev.get("latest_version") != row["latest_version"]:
            hits.append(f"arXiv {row['arxiv_id']} moved from v{prev['latest_version']} to v{row['latest_version']}")
    if old.get("lean") and new.get("lean") and old["lean"].get("tag") != new["lean"].get("tag"):
        hits.append(f"Lean release {old['lean']['tag']} -> {new['lean']['tag']}")
    return hits


def default_sources() -> tuple[list[str], list[str]]:
    """DOIs and arXiv ids this repository's claims actually depend on."""
    return (
        [
            "10.1016/0012-365X(93)90052-U",
            "10.1007/s11227-025-07337-0",
        ],
        [],
    )


def run(root: Path = ROOT, init: bool = False) -> tuple[int, str]:
    baseline_path = root / "watch/baseline.json"
    dois, arxiv_ids = default_sources()
    try:
        current = snapshot(dois, arxiv_ids)
    except (urllib.error.URLError, TimeoutError, OSError, RuntimeError, json.JSONDecodeError) as exc:
        return 2, f"watch fetch failed: {exc}"
    if init or not baseline_path.exists():
        baseline_path.parent.mkdir(parents=True, exist_ok=True)
        baseline_path.write_text(json.dumps(current, indent=2) + "\n")
        return 0, f"baseline written ({len(dois)} DOI(s))"
    old = json.loads(baseline_path.read_text())
    hits = diff(old, current)
    if hits:
        return 1, "new watch hits: " + " | ".join(hits)
    return 0, "no new errata, retractions, arXiv versions, or Lean releases"
