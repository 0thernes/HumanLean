"""Challenge ledger and attack-taxonomy coverage."""

from __future__ import annotations

import json
from pathlib import Path

from .util import ROOT


def load_taxonomy(root: Path = ROOT) -> list[dict]:
    data = json.loads((root / "attacks/taxonomy.json").read_text())
    return data["classes"]


def class_ids(root: Path = ROOT) -> list[str]:
    return [row["id"] for row in load_taxonomy(root)]


def check_coverage(coverage: dict, ids: list[str] | None = None) -> tuple[bool, str]:
    ids = class_ids() if ids is None else ids
    missing = [cid for cid in ids if cid not in coverage]
    extra = [cid for cid in coverage if cid not in set(ids)]
    problems = []
    if missing:
        problems.append("missing " + ",".join(missing))
    if extra:
        problems.append("unknown " + ",".join(extra))
    for cid, row in coverage.items():
        status = row.get("status")
        if status not in {"survived", "not_applicable", "open"}:
            problems.append(f"{cid} bad status")
            continue
        if status == "survived" and not (row.get("evidence") and row.get("check")):
            problems.append(f"{cid} survived without evidence and check")
        if status == "not_applicable" and not row.get("reason"):
            problems.append(f"{cid} not_applicable without reason")
        if status == "open" and not row.get("note"):
            problems.append(f"{cid} open without note")
    if problems:
        return False, "; ".join(problems[:12])
    open_n = sum(1 for row in coverage.values() if row["status"] == "open")
    survived = sum(1 for row in coverage.values() if row["status"] == "survived")
    na = sum(1 for row in coverage.values() if row["status"] == "not_applicable")
    return True, f"taxonomy {survived} survived, {na} n/a, {open_n} open"


def unrefuted(coverage: dict) -> bool:
    """True only when no class is open. Not a guarantee, even then."""
    return all(row.get("status") != "open" for row in coverage.values())


def check_narrative(attacks: list[dict], honesty: str) -> tuple[bool, str]:
    """Narrative challenge ledger, separate from the taxonomy grid."""
    allowed = {"open", "rebutted", "accepted", "partially_accepted"}
    problems = []
    for attack in attacks:
        status = attack.get("status")
        if status not in allowed:
            problems.append(f"{attack.get('id')} bad status {status}")
            continue
        if status == "rebutted" and not attack.get("rebuttal_theorem"):
            problems.append(f"{attack.get('id')} rebutted without a theorem")
        if status == "partially_accepted" and not attack.get("scope_note"):
            problems.append(f"{attack.get('id')} partially accepted without scope")
        if status == "accepted" and honesty in {"proved", "conditional"}:
            problems.append(
                f"{attack.get('id')} accepted but honesty is still {honesty}"
            )
    if problems:
        return False, "; ".join(problems)
    return True, f"{len(attacks)} narrative attack(s) consistent with honesty {honesty}"


def render_markdown(claim_id: str, coverage: dict, attacks: list[dict], classes: list[dict]) -> str:
    lines = [f"# Challenge ledger: {claim_id}", ""]
    lines.append("Unrefuted means every taxonomy class is survived or not applicable. It is not a guarantee.")
    lines.append("")
    lines.append(f"Unrefuted: {str(unrefuted(coverage)).lower()}.")
    lines.append("")
    lines.append("## Taxonomy")
    lines.append("")
    lines.append("| Class | Family | Status | Record |")
    lines.append("| --- | --- | --- | --- |")
    by_id = {row["id"]: row for row in classes}
    for cid, row in coverage.items():
        family = by_id.get(cid, {}).get("family", "")
        if row["status"] == "survived":
            record = row["evidence"]
        elif row["status"] == "not_applicable":
            record = row["reason"]
        else:
            record = row["note"]
        record = record.replace("|", "\\|").replace("\n", " ")
        lines.append(f"| `{cid}` | {family} | {row['status']} | {record} |")
    lines.append("")
    lines.append("## Narrative attacks")
    lines.append("")
    for attack in attacks:
        lines.append(f"### {attack['id']} ({attack['status']})")
        lines.append("")
        lines.append(attack["summary"])
        lines.append("")
        if attack.get("rebuttal_theorem"):
            lines.append(f"Rebuttal theorem: `{attack['rebuttal_theorem']}`.")
            lines.append("")
        if attack.get("scope_note"):
            lines.append(attack["scope_note"])
            lines.append("")
    return "\n".join(lines)
