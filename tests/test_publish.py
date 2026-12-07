import hashlib
import unittest
from pathlib import Path

from humanlean.publish import LAYERS, SOURCE_SHA256, ipfs_cid_v1

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = {"automated", "automated-after-one-time-setup", "requires-Alex", "N/A"}


class Publish(unittest.TestCase):
    def test_source_bytes(self):
        raw = (ROOT / "docs/source/ALEX_PROVENANCE_PUBLISHING.txt").read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), SOURCE_SHA256)
        self.assertIn(b"CCNY 4.0", raw)
        notes = (ROOT / "docs/source/ALEX_PROVENANCE_PUBLISHING_NOTES.md").read_text()
        self.assertIn("CC BY 4.0", notes)
        self.assertIn("not PhilPapers", notes)

    def test_layers_cover_1_through_16(self):
        layers = {row[1] for row in LAYERS}
        self.assertTrue(set(range(1, 17)) <= layers)
        for row in LAYERS:
            self.assertIn(row[3], ALLOWED)

    def test_cid_is_stable(self):
        first = ipfs_cid_v1(b"humanlean")
        self.assertEqual(first, ipfs_cid_v1(b"humanlean"))
        self.assertTrue(first.startswith("b"))

    def test_spelling(self):
        notice = (ROOT / "NOTICE").read_text()
        self.assertIn("CC BY 4.0", notice)
        self.assertIn("Alexander Stephen Donahue", notice)
        self.assertIn("0009-0006-8168-9648", notice)
        license_text = (ROOT / "docs/LICENSE").read_text()
        self.assertIn("CC BY 4.0", license_text)
        self.assertIn("not spelled CCNY 4.0", license_text)
