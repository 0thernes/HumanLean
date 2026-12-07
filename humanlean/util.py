"""Small shared helpers. Standard library only."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PERMITTED = {"propext", "Classical.choice", "Quot.sound"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def strip_lean_comments(src: str) -> str:
    out: list[str] = []
    i = 0
    n = len(src)
    while i < n:
        if src.startswith("/-", i):
            j = src.find("-/", i + 2)
            if j < 0:
                break
            out.append(" ")
            i = j + 2
            continue
        if src.startswith("--", i):
            j = src.find("\n", i)
            out.append("\n" if j >= 0 else "")
            i = n if j < 0 else j
            continue
        out.append(src[i])
        i += 1
    return "".join(out)


def normalize_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def read_json(path: Path) -> dict:
    import json

    return json.loads(path.read_text())


def write_json(path: Path, obj) -> None:
    import json

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, sort_keys=False) + "\n")
