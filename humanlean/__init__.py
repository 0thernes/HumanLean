"""HumanLean: certificates for human-AI claims."""

__version__ = "0.1.0"

PERMITTED_AXIOMS = ("propext", "Classical.choice", "Quot.sound")
PINNED_TOOLCHAIN = "leanprover/lean4:v4.35.0"
# Stable release that shipped the fix for leanprover/lean4#14576 (PR #14577).
# Verified against the GitHub issue, the merge commit a39eab69, and the v4.32.2 tag.
FIRST_FIXED_STABLE = (4, 32, 2)
# Nightlies dated before the fix are unsound even when their version number is higher.
# Issue #14576 was reproduced on 4.34.0-nightly-2026-07-27.
NIGHTLY_FIX_DATE = (2026, 7, 29)
