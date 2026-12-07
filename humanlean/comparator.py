"""Structural comparator.

This checks that each named theorem has the same binders and type in the
Challenge file and the Solution file, and that the Solution body is not sorry.
It is not the leanprover/comparator binary. That binary is not installed here.
"""

from __future__ import annotations

import re
from pathlib import Path

from .util import normalize_ws, strip_lean_comments

_NS = re.compile(r"\bnamespace\s+([A-Za-z0-9_.']+)")
_END = re.compile(r"\bend\s+([A-Za-z0-9_.']+)")
_THM = re.compile(r"\btheorem\s+([A-Za-z0-9_']+)")


def _signature_at(text: str, start: int) -> str:
    depth = 0
    i = start
    while i < len(text):
        ch = text[i]
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth = max(0, depth - 1)
        elif ch == ":" and i + 1 < len(text) and text[i + 1] == "=" and depth == 0:
            return text[start:i]
        i += 1
    raise ValueError("theorem has no :=")


def _body_at(text: str, start: int) -> str:
    depth = 0
    i = start
    while i < len(text):
        ch = text[i]
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth = max(0, depth - 1)
        elif text.startswith(":=", i) and depth == 0:
            return text[i + 2 : i + 80]
        i += 1
    return ""


def extract_theorems(src: str) -> dict[str, str]:
    text = strip_lean_comments(src)
    namespaces: list[str] = []
    found: dict[str, str] = {}
    i = 0
    while i < len(text):
        ns = _NS.match(text, i)
        if ns and (i == 0 or not (text[i - 1].isalnum() or text[i - 1] == "_")):
            namespaces.append(ns.group(1))
            i = ns.end()
            continue
        end = _END.match(text, i)
        if end and namespaces:
            namespaces.pop()
            i = end.end()
            continue
        thm = _THM.match(text, i)
        if thm:
            local = thm.group(1)
            full = ".".join(namespaces + [local]) if namespaces else local
            sig = normalize_ws(_signature_at(text, thm.end()))
            found[full] = sig
            i = thm.end()
            continue
        i += 1
    return found


def compare_files(challenge: Path, solution: Path, names: list[str]) -> tuple[bool, str]:
    ch = extract_theorems(challenge.read_text())
    sol = extract_theorems(solution.read_text())
    problems = []
    for name in names:
        if name not in ch:
            problems.append(f"{name} missing from {challenge.name}")
            continue
        if name not in sol:
            problems.append(f"{name} missing from {solution.name}")
            continue
        if ch[name] != sol[name]:
            problems.append(f"{name} signature mismatch")
    sorry = solution_uses_sorry(solution, [name.split(".")[-1] for name in names])
    for name in sorry:
        problems.append(f"{name} solution is sorry")
    if problems:
        return False, "; ".join(problems)
    return True, f"{len(names)} theorem(s) match in {challenge.name} and {solution.name}"


def solution_uses_sorry(path: Path, local_names: list[str]) -> list[str]:
    text = strip_lean_comments(path.read_text())
    bad = []
    for name in local_names:
        match = re.search(rf"\btheorem\s+{re.escape(name)}\b", text)
        if not match:
            continue
        body = _body_at(text, match.end())
        if re.match(r"\s*sorry\b", body):
            bad.append(name)
    return bad
