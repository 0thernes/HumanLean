"""Scanner tests that do not clone a repository."""

import unittest

from humanlean.audit import STATUS_ID, scan_text


class ScanTests(unittest.TestCase):
    def test_comment_is_not_a_sorry(self):
        text = "-- Prove this. No sorry, no axiom, no native_decide.\ntheorem T : True := by trivial\n"
        rules = {hit["rule"] for hit in scan_text(text)}
        self.assertNotIn("sorry", rules)
        self.assertNotIn("native_decide", rules)
        self.assertNotIn("axiom", rules)

    def test_real_sorry_is_a_hit(self):
        text = "theorem T : True := by\n  sorry\n"
        rules = {hit["rule"] for hit in scan_text(text)}
        self.assertIn("sorry", rules)

    def test_nested_trivial_is_not_the_main_proof(self):
        text = (
            "theorem OMA.solution : True := by\n"
            "  intro I\n"
            "  have : True := by trivial\n"
            "  exact this\n"
        )
        rules = {hit["rule"] for hit in scan_text(text)}
        self.assertNotIn("trivial_main", rules)

    def test_immediate_trivial_is_the_main_proof(self):
        text = "theorem OMA.solution : True := by trivial\n"
        rules = {hit["rule"] for hit in scan_text(text)}
        self.assertIn("trivial_main", rules)

    def test_status_id(self):
        html = '<div class="problem-text" id=neutral>'
        self.assertEqual(STATUS_ID.search(html).group(1), "neutral")


if __name__ == "__main__":
    unittest.main()
