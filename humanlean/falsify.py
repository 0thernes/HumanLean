"""Executable falsifiers.

A clean run means the named check did not refute the claim. That is "unrefuted
on this check," not a guarantee. Collatz is not searched for a cycle here.
"""

from __future__ import annotations

from .replay import compare_to_lean, exact_small_certificate


def arith() -> tuple[bool, str]:
    for n in range(5001):
        if n + n != 2 * n:
            return False, f"counterexample n={n}"
    return True, "no counterexample for n = 0..5000"


def comb() -> tuple[bool, str]:
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                if not (a == b or a == c or b == c):
                    return False, f"non-colliding triple {(a, b, c)}"
    swapped_ok = any(a != b for a in (0, 1) for b in (0, 1))
    if not swapped_ok:
        return False, "swapped pigeon unexpectedly had no distinct pair"
    return True, "all 8 triples in Fin 2 collide; a swapped pair of values need not"


def cond() -> tuple[bool, str]:
    def checked(ok, bound=8):
        return all(ok(n) for n in range(bound + 1))

    always = lambda _n: True
    never = lambda _n: False
    if not (checked(always) and always(8)):
        return False, "the always-true checker should satisfy the conditional claim"
    if checked(never) and never(8):
        return False, "a checker cannot be both universally true and false at 8"
    if never(8):
        return False, "the bare conclusion was not refuted"
    return True, "hver is satisfiable, and the bare conclusion ok 8 = true is false"


def collatz() -> tuple[bool, str]:
    exact = exact_small_certificate()
    if not all(exact[k] for k in ("unimodular", "three_q_lt_two_p", "two_p_lt_three_q", "three_K_lt_two_period")):
        return False, f"exact 2^18 integer check failed: {exact}"
    reports = compare_to_lean()
    bad = [r for r in reports if not r["agree"]]
    if bad:
        return False, f"replay disagreed at B={bad[0]['B']}"
    return True, (
        "replay agrees at 2^18, 2^40, 2^60, and 2^71. "
        "This does not search for a Collatz cycle and does not prove Collatz."
    )


CHECKS = {
    "arith-double": arith,
    "comb-pigeon": comb,
    "cond-checked": cond,
    "collatz-cycle-bound": collatz,
}
