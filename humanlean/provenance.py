"""Manifests, RFC 3161 timestamps, OpenTimestamps proofs, SWHID requests.

Stamp creation needs the network. Verification of a missing stamp is pending,
not a pass. A digest mismatch is a failure.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

from .util import ROOT

SKIP_PARTS = {".lake", ".git", "__pycache__", "build", "stamps", "_cache"}
SKIP_FILES = {"MANIFEST.sha256", "SHA256SUMS", "provenance/swhid.json"}
OTS_MAGIC = b"\x00OpenTimestamps\x00\x00Proof\x00\xbf\x89\xe2\xe8\x84\xe8\x92\x94"
SHA256_OID = bytes.fromhex("0609608648016503040201")
OTS_CALENDARS = (
    "https://alice.btc.calendar.opentimestamps.org/digest",
    "https://bob.btc.calendar.opentimestamps.org/digest",
    "https://finney.calendar.eternitywall.com/digest",
)
DIGICERT = "http://timestamp.digicert.com"
FREETSA = "https://freetsa.org/tsr"
SWH_ORIGIN = "https://github.com/0thernes/HumanLean"


def manifest_paths(root: Path = ROOT) -> list[Path]:
    paths = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if any(part in SKIP_PARTS for part in path.parts):
            continue
        if rel in SKIP_FILES or rel.endswith(".pyc"):
            continue
        paths.append(path)
    return sorted(paths, key=lambda p: p.relative_to(root).as_posix())


def render_manifest(root: Path = ROOT) -> str:
    lines = []
    for path in manifest_paths(root):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        rel = path.relative_to(root).as_posix()
        lines.append(f"{digest}  {rel}")
    return "\n".join(lines) + "\n"


def write_manifest(root: Path = ROOT) -> Path:
    text = render_manifest(root)
    (root / "MANIFEST.sha256").write_text(text)
    (root / "SHA256SUMS").write_text(text)
    return root / "MANIFEST.sha256"


def check_manifest(root: Path = ROOT) -> tuple[bool, str]:
    path = root / "MANIFEST.sha256"
    if not path.exists():
        return False, "MANIFEST.sha256 missing"
    expected = path.read_text()
    sums = root / "SHA256SUMS"
    if sums.exists() and sums.read_text() != expected:
        return False, "SHA256SUMS disagrees with MANIFEST.sha256"
    actual = render_manifest(root)
    if actual != expected:
        exp_lines = set(expected.splitlines())
        act_lines = set(actual.splitlines())
        missing = len(exp_lines - act_lines)
        extra = len(act_lines - exp_lines)
        return False, f"manifest drift ({missing} stale, {extra} new)"
    return True, f"{len(expected.splitlines())} files"


def _sha256(path: Path) -> bytes:
    return hashlib.sha256(path.read_bytes()).digest()


def verify_ots(target: Path, ots_path: Path) -> tuple[str, str]:
    if not ots_path.exists():
        return "pending", f"missing {ots_path.name}"
    digest = _sha256(target)
    raw = ots_path.read_bytes()
    if not raw.startswith(OTS_MAGIC):
        return "failed", "OTS magic mismatch"
    if raw[len(OTS_MAGIC)] != 0x01 or raw[len(OTS_MAGIC) + 1] != 0x08:
        return "failed", "OTS header is not version 1 SHA-256"
    embedded = raw[len(OTS_MAGIC) + 2 : len(OTS_MAGIC) + 2 + 32]
    if embedded != digest:
        return "failed", "OTS digest does not match the manifest"
    calendars = raw.count(bytes.fromhex("83dfe30d2ef90c8e"))
    if calendars < 1:
        return "pending", "OTS file has no pending calendar attestation yet"
    return "verified", f"OTS digest matches ({calendars} calendar attestation(s), not yet upgraded to a Bitcoin block)"


def verify_tsr(target: Path, tsr_path: Path) -> tuple[str, str]:
    if not tsr_path.exists():
        return "pending", f"missing {tsr_path.name}"
    raw = tsr_path.read_bytes()
    digest = _sha256(target)
    if not raw.startswith(b"\x30"):
        return "failed", "TSR is not a DER sequence"
    if SHA256_OID not in raw:
        return "failed", "TSR missing SHA-256 OID"
    if b"\x04\x20" + digest not in raw:
        return "failed", "TSR digest does not match the manifest"
    openssl = shutil.which("openssl")
    if not openssl:
        return "pending", "digest is present but openssl is missing, so status was not checked"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td) / "reply.tsr"
        tmp.write_bytes(raw)
        proc = subprocess.run(
            [openssl, "ts", "-reply", "-in", str(tmp), "-text"],
            capture_output=True,
            text=True,
            check=False,
        )
    if proc.returncode != 0:
        return "failed", proc.stderr.strip()[:200]
    if "Status: Granted" not in proc.stdout:
        return "failed", "TSR status is not Granted"
    return "verified", "RFC 3161 reply is Granted and the digest matches"


def stamp(root: Path = ROOT, target: Path | None = None, tsa: str = DIGICERT) -> dict[str, str]:
    """Create stamps if the public timestamp services answer. Failures stay pending.

    RFC 3161 tries DigiCert first. FreeTSA is the fallback. A short or error body is pending.
    """
    target = target or (root / "MANIFEST.sha256")
    out_dir = root / "stamps"
    out_dir.mkdir(exist_ok=True)
    stem = target.name
    result = {"tsa_primary": tsa}
    result["tsr"] = _stamp_tsr(target, out_dir / f"{stem}.tsr", tsa)
    if result["tsr"].startswith("pending"):
        fallback = FREETSA if tsa != FREETSA else DIGICERT
        result["tsr_fallback_tsa"] = fallback
        result["tsr_fallback"] = _stamp_tsr(target, out_dir / f"{stem}.tsr", fallback)
    result["ots"] = _stamp_ots(target, out_dir / f"{stem}.ots")
    return result


def _stamp_tsr(target: Path, dest: Path, tsa: str = FREETSA) -> str:
    openssl = shutil.which("openssl")
    if not openssl:
        return "pending: openssl missing"
    try:
        with tempfile.TemporaryDirectory() as td:
            tsq = Path(td) / "req.tsq"
            subprocess.run(
                [openssl, "ts", "-query", "-data", str(target), "-sha256", "-cert", "-no_nonce", "-out", str(tsq)],
                check=True,
                capture_output=True,
            )
            req = urllib.request.Request(
                tsa,
                data=tsq.read_bytes(),
                headers={"Content-Type": "application/timestamp-query", "User-Agent": "HumanLean/0.2.0"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                body = resp.read()
        if len(body) < 128:
            return "pending: short TSR"
        dest.write_bytes(body)
        return f"wrote {dest.name} ({len(body)} bytes)"
    except (urllib.error.URLError, subprocess.CalledProcessError, TimeoutError, OSError) as exc:
        return f"pending: {exc}"


def _stamp_ots(target: Path, dest: Path) -> str:
    digest = _sha256(target)
    branches = []
    errors = []
    for url in OTS_CALENDARS:
        req = urllib.request.Request(
            url,
            data=digest,
            headers={
                "Accept": "application/vnd.opentimestamps.v1",
                "Content-Type": "application/x-www-form-urlencoded",
                "User-Agent": "HumanLean/0.1.0",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                body = resp.read()
            if len(body) >= 16:
                branches.append(body)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            errors.append(str(exc))
    if not branches:
        return "pending: " + "; ".join(errors[:2])
    buf = bytearray(OTS_MAGIC)
    buf.append(0x01)
    buf.append(0x08)
    buf.extend(digest)
    for i, branch in enumerate(branches):
        if i + 1 < len(branches):
            buf.append(0xFF)
        buf.extend(branch)
    dest.write_bytes(bytes(buf))
    return f"wrote {dest.name} ({len(branches)} calendar(s))"


def swhid_record(root: Path = ROOT) -> dict:
    path = root / "provenance/swhid.json"
    if path.exists():
        return json.loads(path.read_text())
    return {
        "status": "pending",
        "origin": SWH_ORIGIN,
        "swhid": None,
        "note": (
            "No Software Heritage identifier has been returned for this revision. "
            "For a git origin, swh:1:rev:<sha1> is the git commit id once the archive "
            "ingests it. A local git SHA is not by itself an archive record."
        ),
    }


def request_swh_save(origin: str = SWH_ORIGIN) -> dict:
    url = "https://archive.softwareheritage.org/api/1/origin/save/git/url/" + origin + "/"
    req = urllib.request.Request(url, data=b"", headers={"User-Agent": "HumanLean/0.1.0"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read().decode()
            return {"status": "submitted", "http": resp.status, "body": body[:2000]}
    except urllib.error.HTTPError as exc:
        return {"status": "pending", "http": exc.code, "body": exc.read().decode()[:2000]}
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {"status": "pending", "error": str(exc)}
