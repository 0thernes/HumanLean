"""Second-language recomputation of the Collatz cycle bounds.

This is a computed check. It is not a Lean proof. Exact integer comparisons are
used for the 2^18 certificate. The 10^10-scale bounds use high-precision
logarithms and are labeled computed.
"""

from __future__ import annotations

from decimal import Decimal, getcontext, ROUND_FLOOR

getcontext().prec = 120

LOG2_3 = Decimal(3).ln() / Decimal(2).ln()

# Anchors proved in vendor/collatz-contfrac (Lean), used only as the expected
# agreement target for this recomputation.
LEAN_ANCHORS = (
    {
        "B": 2**18,
        "odd_steps": 971,
        "period": 1539,
        "upper": (485, 306),
        "lower": (1054, 665),
        "honesty": "proved",
        "hypothesis": None,
    },
    {
        "B": 2**40,
        "odd_steps": 10781274,
        "period": 17087915,
        "upper": (301994, 190537),
        "lower": (16785921, 10590737),
        "honesty": "conditional",
        "hypothesis": "hver",
    },
    {
        "B": 2**60,
        "odd_steps": 397573379,
        "period": 630138897,
        "upper": (272500658, 171928773),
        "lower": (357638239, 225644606),
        "honesty": "conditional",
        "hypothesis": "hver",
    },
    {
        "B": 2**71,
        "odd_steps": 72057431991,
        "period": 114208327604,
        "upper": (10439860591, 6586818670),
        "lower": (103768467013, 65470613321),
        "honesty": "conditional",
        "hypothesis": "hver",
    },
)


def continued_fraction(terms: int = 80) -> list[int]:
    x = LOG2_3
    cf: list[int] = []
    for _ in range(terms):
        t = int(x)
        cf.append(t)
        frac = x - t
        if frac == 0:
            break
        x = 1 / frac
    return cf


def convergents(cf: list[int]) -> list[tuple[int, int]]:
    p0, p1 = 0, 1
    q0, q1 = 1, 0
    out: list[tuple[int, int]] = []
    for t in cf:
        p0, p1 = p1, t * p1 + p0
        q0, q1 = q1, t * q1 + q0
        out.append((p1, q1))
    return out


def farey_pairs(terms: int = 80) -> list[tuple[tuple[int, int], tuple[int, int]]]:
    cf = continued_fraction(terms)
    conv = convergents(cf)
    pairs = []
    for n in range(1, len(conv) - 1):
        pn, qn = conv[n]
        pm, qm = conv[n - 1]
        step = cf[n + 1]
        for k in range(0, step + 1):
            p, q = pm + k * pn, qm + k * qn
            if q == 0 or qn == 0:
                continue
            left = (Decimal(p) / Decimal(q)) > LOG2_3
            right = (Decimal(pn) / Decimal(qn)) > LOG2_3
            if left == right:
                continue
            upper, lower = ((p, q), (pn, qn)) if left else ((pn, qn), (p, q))
            det = upper[0] * lower[1] - lower[0] * upper[1]
            if det != 1:
                continue
            pairs.append((upper, lower))
    return pairs


def _admits(limit_plus: int, upper: tuple[int, int]) -> bool:
    """True when p/q > log2(3 + 1/L), i.e. the certificate inequality can hold."""
    p, q = upper
    log_target = (Decimal(3) + Decimal(1) / Decimal(limit_plus)).ln() / Decimal(2).ln()
    return Decimal(p) - Decimal(q) * log_target > 0


def best_window(bound: int, pairs=None) -> dict:
    pairs = farey_pairs() if pairs is None else pairs
    best = None
    limit = bound + 1
    for upper, lower in pairs:
        if not _admits(limit, upper):
            continue
        odd_steps = upper[1] + lower[1]
        if best is None or odd_steps > best["odd_steps"]:
            best = {
                "B": bound,
                "odd_steps": odd_steps,
                "upper": upper,
                "lower": lower,
                "period": period_bound(odd_steps),
            }
    if best is None:
        raise RuntimeError(f"no Farey window admitted at B={bound}")
    return best


def period_bound(odd_steps: int) -> int:
    """Least D such that 2^(D-1) <= 3^K, computed as floor(K log2 3) + 1."""
    value = Decimal(odd_steps) * LOG2_3
    floored = int(value.to_integral_value(rounding=ROUND_FLOOR))
    return floored + 1


def exact_small_certificate() -> dict:
    """Exact integer checks for the unconditional 2^18 anchor. Not a proof."""
    upper, lower = (485, 306), (1054, 665)
    return {
        "unimodular": upper[0] * lower[1] - lower[0] * upper[1] == 1,
        "three_q_lt_two_p": 3**306 < 2**485,
        "two_p_lt_three_q": 2**1054 < 3**665,
        "three_K_lt_two_period": 3**971 < 2**1539,
        "odd_steps": 306 + 665,
        "period": 1539,
    }


def staircase(bounds: list[int] | None = None) -> list[dict]:
    pairs = farey_pairs()
    if bounds is None:
        bounds = [2**k for k in range(1, 73)]
    rows = []
    for bound in bounds:
        row = best_window(bound, pairs)
        row["honesty"] = "computed"
        rows.append(row)
    return rows


def compare_to_lean() -> list[dict]:
    pairs = farey_pairs()
    reports = []
    for anchor in LEAN_ANCHORS:
        got = best_window(anchor["B"], pairs)
        period = period_bound(anchor["odd_steps"])
        agree = (
            got["odd_steps"] == anchor["odd_steps"]
            and got["upper"] == anchor["upper"]
            and got["lower"] == anchor["lower"]
            and period == anchor["period"]
        )
        reports.append(
            {
                "B": anchor["B"],
                "agree": agree,
                "lean_honesty": anchor["honesty"],
                "hypothesis": anchor["hypothesis"],
                "expected_odd_steps": anchor["odd_steps"],
                "got_odd_steps": got["odd_steps"],
                "expected_period": anchor["period"],
                "got_period": period,
                "expected_upper": anchor["upper"],
                "got_upper": got["upper"],
                "expected_lower": anchor["lower"],
                "got_lower": got["lower"],
            }
        )
    return reports
