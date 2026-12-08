"""Reject sorry, native_decide, extern, and implemented_by outside Challenge files."""

from __future__ import annotations

import re
from pathlib import Path

from .util import ROOT, strip_lean_comments

SKIP_DIRS = {".lake", ".git", "__pycache__", "build", "fixtures"}
# Palomar Challenge files are the statements. Their bodies are sorry on purpose.
CHALLENGE_NAMES = {"Challenge.lean", "PalomarChallenge.lean"}
PATTERNS = (
    ("sorry", re.compile(r"\bsorry\b")),
    ("native_decide", re.compile(r"\bnative_decide\b")),
    ("implemented_by", re.compile(r"\bimplemented_by\b")),
    ("extern", re.compile(r"@\[extern\b|\bimplemented_by\b|(?<![\w.])extern\s")),
)


def iter_lean_files(root: Path = ROOT):
    for path in root.rglob("*.lean"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        yield path


def scan(root: Path = ROOT) -> list[dict]:
    hits = []
    for path in iter_lean_files(root):
        text = strip_lean_comments(path.read_text(errors="replace"))
        allow_sorry = path.name.endswith("Challenge.lean")
        for name, pat in PATTERNS:
            if name == "sorry" and allow_sorry:
                continue
            if name == "extern":
                # The extern pattern also matches implemented_by; keep one finding.
                pass
            for match in pat.finditer(text):
                if name == "extern" and "implemented_by" in match.group(0):
                    continue
                line = text.count("\n", 0, match.start()) + 1
                hits.append(
                    {
                        "file": str(path.relative_to(root)),
                        "rule": name,
                        "line": line,
                    }
                )
    return hits


def check(root: Path = ROOT) -> tuple[bool, str]:
    hits = scan(root)
    if not hits:
        return True, f"banned-token scan clean ({sum(1 for _ in iter_lean_files(root))} Lean files)"
    preview = "; ".join(f"{h['file']}:{h['line']} {h['rule']}" for h in hits[:8])
    return False, f"{len(hits)} banned token(s): {preview}"
