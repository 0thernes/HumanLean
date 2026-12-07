"""Argument graph and dependency blast radius."""

from __future__ import annotations

from collections import defaultdict

from .replay import LEAN_ANCHORS, best_window, farey_pairs

# Edges point from a dependent to the thing it rests on.
EDGES = [
    {"from": "claim:arith-double", "to": "toolchain:v4.35.0", "rel": "depends_on"},
    {"from": "claim:comb-pigeon", "to": "toolchain:v4.35.0", "rel": "depends_on"},
    {"from": "claim:cond-checked", "to": "toolchain:v4.35.0", "rel": "depends_on"},
    {"from": "claim:cond-checked", "to": "hyp:checked-8", "rel": "depends_on"},
    {"from": "claim:collatz-971", "to": "toolchain:v4.35.0", "rel": "depends_on"},
    {"from": "claim:collatz-971", "to": "lemma:elements-gt-2pow18", "rel": "depends_on"},
    {"from": "claim:collatz-971", "to": "lemma:cf_cycle_bound_of_cert", "rel": "depends_on"},
    {"from": "claim:collatz-971", "to": "lemma:cf_best_upper_approx", "rel": "depends_on"},
    {"from": "claim:collatz-971", "to": "source:eliahou-1993", "rel": "depends_on"},
    {"from": "claim:collatz-barina", "to": "toolchain:v4.35.0", "rel": "depends_on"},
    {"from": "claim:collatz-barina", "to": "lemma:elements-gt-of-verified", "rel": "depends_on"},
    {"from": "claim:collatz-barina", "to": "lemma:cf_cycle_bound_of_cert", "rel": "depends_on"},
    {"from": "claim:collatz-barina", "to": "hyp:hver-2pow71", "rel": "depends_on"},
    {"from": "claim:collatz-barina", "to": "source:barina-2025", "rel": "depends_on"},
    {"from": "claim:collatz-barina", "to": "source:eliahou-1993", "rel": "depends_on"},
    {"from": "hyp:hver-2pow71", "to": "const:B", "rel": "depends_on"},
    {"from": "lemma:elements-gt-of-verified", "to": "const:B", "rel": "depends_on"},
    {"from": "toolchain:v4.35.0", "to": "bug:lean4-14576", "rel": "mitigates"},
    {"from": "claim:collatz-conjecture", "to": "claim:collatz-971", "rel": "not_implied_by"},
    {"from": "claim:collatz-conjecture", "to": "claim:collatz-barina", "rel": "not_implied_by"},
]

NODES = [
    {"id": "claim:arith-double", "kind": "claim", "honesty": "proved"},
    {"id": "claim:comb-pigeon", "kind": "claim", "honesty": "proved"},
    {"id": "claim:cond-checked", "kind": "claim", "honesty": "conditional"},
    {"id": "claim:collatz-971", "kind": "claim", "honesty": "proved", "claim_id": "collatz-cycle-bound"},
    {"id": "claim:collatz-barina", "kind": "claim", "honesty": "conditional", "claim_id": "collatz-cycle-bound"},
    {
        "id": "claim:collatz-conjecture",
        "kind": "claim",
        "honesty": "conjectured",
        "note": "Not a certified claim. The cycle bounds do not imply it.",
    },
    {"id": "hyp:checked-8", "kind": "hypothesis"},
    {"id": "hyp:hver-2pow71", "kind": "hypothesis", "name": "hver"},
    {"id": "const:B", "kind": "constant", "note": "Verification limit. The bound is a staircase in B."},
    {"id": "lemma:elements-gt-2pow18", "kind": "lemma"},
    {"id": "lemma:elements-gt-of-verified", "kind": "lemma"},
    {"id": "lemma:cf_cycle_bound_of_cert", "kind": "lemma"},
    {"id": "lemma:cf_best_upper_approx", "kind": "lemma"},
    {"id": "source:eliahou-1993", "kind": "paper", "doi": "10.1016/0012-365X(93)90052-U"},
    {"id": "source:barina-2025", "kind": "paper", "doi": "10.1007/s11227-025-07337-0"},
    {"id": "toolchain:v4.35.0", "kind": "toolchain"},
    {"id": "bug:lean4-14576", "kind": "erratum", "fixed_in_stable": "4.32.2"},
]


def staircase_rows() -> list[dict]:
    pairs = farey_pairs()
    rows = []
    for anchor in LEAN_ANCHORS:
        row = best_window(anchor["B"], pairs)
        row["lean_odd_steps"] = anchor["odd_steps"]
        row["lean_period"] = anchor["period"]
        row["lean_honesty"] = anchor["honesty"]
        row["hypothesis"] = anchor["hypothesis"]
        row["agrees_with_lean"] = (
            row["odd_steps"] == anchor["odd_steps"] and row["period"] == anchor["period"]
        )
        rows.append(row)
    return rows


def graph_document() -> dict:
    return {
        "nodes": NODES,
        "edges": EDGES,
        "staircase": staircase_rows(),
        "note": (
            "Computed staircase rows are labeled computed even when they agree with a "
            "Lean anchor. Agreement is not a second proof. The Collatz conjecture node "
            "is conjectured and is not implied by either bound."
        ),
    }


def blast_radius(tainted: set[str], edges: list[dict] | None = None) -> set[str]:
    """Nodes that depend, directly or through depends_on, on a tainted node.

    `mitigates` and `not_implied_by` do not propagate taint. Tainting
    bug:lean4-14576 therefore does not by itself taint toolchain:v4.35.0.
    """
    edges = EDGES if edges is None else edges
    reverse: dict[str, set[str]] = defaultdict(set)
    for edge in edges:
        if edge["rel"] == "depends_on":
            reverse[edge["to"]].add(edge["from"])
    seen = set(tainted)
    stack = list(tainted)
    while stack:
        cur = stack.pop()
        for dep in reverse.get(cur, ()):
            if dep not in seen:
                seen.add(dep)
                stack.append(dep)
    return seen


def affected_claims(tainted: set[str]) -> list[str]:
    return sorted(node for node in blast_radius(tainted) if node.startswith("claim:"))
