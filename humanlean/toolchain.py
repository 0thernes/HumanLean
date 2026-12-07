"""Pin Lean v4.35.0 and refuse kernels known to be unsound."""

from __future__ import annotations

import re
from pathlib import Path

from . import FIRST_FIXED_STABLE, NIGHTLY_FIX_DATE, PINNED_TOOLCHAIN
from .util import ROOT

_NIGHTLY = re.compile(r"nightly-(\d{4})-(\d{2})-(\d{2})")
_STABLE = re.compile(r"v?(\d+)\.(\d+)\.(\d+)")


def version_tuple(text: str) -> tuple[int, int, int] | None:
    match = _STABLE.search(text)
    if not match:
        return None
    return tuple(int(x) for x in match.groups())  # type: ignore[return-value]


def is_known_unsound(toolchain: str) -> tuple[bool, str]:
    """Return whether this toolchain string is on the refused list.

    Stable versions strictly older than v4.32.2 are refused.
    A nightly dated before 2026-07-29 is refused even if its version number
    is greater than 4.32.2. Issue lean4#14576 was reproduced on
    4.34.0-nightly-2026-07-27, and the fix shipped in stable v4.32.2
    (PR #14577). The third-party claim "affected ≤ v4.31.0" is not used:
    it contradicts that nightly.
    """
    nightly = _NIGHTLY.search(toolchain)
    if nightly:
        y, m, d = (int(x) for x in nightly.groups())
        if (y, m, d) < NIGHTLY_FIX_DATE:
            return True, (
                f"nightly {y:04d}-{m:02d}-{d:02d} predates the #14576 fix date "
                f"{NIGHTLY_FIX_DATE[0]:04d}-{NIGHTLY_FIX_DATE[1]:02d}-{NIGHTLY_FIX_DATE[2]:02d}"
            )
        return False, "nightly on or after the fix date"
    version = version_tuple(toolchain)
    if version is None:
        return True, "unparseable toolchain"
    if version < FIRST_FIXED_STABLE:
        return True, f"{version} is older than the v4.32.2 fix for lean4#14576"
    return False, f"{version} is a stable release at or after v4.32.2"


def check_pin(root: Path = ROOT) -> tuple[bool, str]:
    path = root / "lean-toolchain"
    text = path.read_text().strip()
    if text != PINNED_TOOLCHAIN:
        return False, f"lean-toolchain is {text!r}, pin is {PINNED_TOOLCHAIN!r}"
    bad, why = is_known_unsound(text)
    if bad:
        return False, why
    vendor = root / "vendor/collatz-contfrac/atlas-lean/lean-toolchain"
    vendor_text = vendor.read_text().strip()
    if vendor_text != PINNED_TOOLCHAIN:
        return False, f"vendor toolchain is {vendor_text!r}"
    return True, text
