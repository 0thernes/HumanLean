import json
import tempfile
import unittest
from pathlib import Path

from humanlean import overfull


class OverfullTests(unittest.TestCase):
    def test_tamper_points_last_theorem_elsewhere(self):
        lines = [
            {"meta": {"format": {"version": "3.1.0"}}},
            {"ie": 4, "sort": 1},
            {"ie": 5, "sort": 1},
            {"thm": {"all": [1], "levelParams": [], "name": 1, "type": 4, "value": 5}},
        ]
        with tempfile.TemporaryDirectory() as d:
            src, dst = Path(d) / "a.ndjson", Path(d) / "b.ndjson"
            src.write_text("\n".join(json.dumps(x) for x in lines) + "\n")
            self.assertTrue(overfull.tamper(src, dst))
            last = json.loads(dst.read_text().splitlines()[-1])
            self.assertEqual(last["thm"]["value"], 4)
            self.assertEqual(json.loads(src.read_text().splitlines()[-1])["thm"]["value"], 5)

    def test_tamper_without_theorem(self):
        with tempfile.TemporaryDirectory() as d:
            src, dst = Path(d) / "a.ndjson", Path(d) / "b.ndjson"
            src.write_text(json.dumps({"ie": 1, "sort": 0}) + "\n")
            self.assertFalse(overfull.tamper(src, dst))

    def test_pinned_commit_is_full_sha(self):
        self.assertRegex(overfull.OVERFULL_COMMIT, r"^[0-9a-f]{40}$")
        self.assertTrue(all(t[2] > 0 for t in overfull.OVERFULL_TARGETS))


if __name__ == "__main__":
    unittest.main()
