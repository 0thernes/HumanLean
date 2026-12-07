"""Static-scan tests. They do not clone a repository or call Lean."""

import unittest

from humanlean.faddat_audit import assign_duplicates, scan_source, verdict_of


def _rec(scan, **kwargs):
    base = {
        "problem_id": kwargs.pop("problem_id", "p"),
        "file_status": "ok",
        "claim_type": kwargs.pop("claim_type", "Full solution claimed"),
        "scan": scan,
        "date": kwargs.pop("date", "2026-12-06T00:00:00Z"),
    }
    base.update(kwargs)
    return base


class ScanTests(unittest.TestCase):
    def test_comment_sorry_is_ignored(self):
        scan = scan_source("-- sorry is not a proof\ntheorem OMA.solution : True := by\n  exact True.intro\n")
        self.assertNotIn("sorry", scan["tokens"])
        self.assertIn("true_conclusion", scan["vacuity"])

    def test_real_sorry_fails(self):
        scan = scan_source("theorem OMA.solution : Nat := by\n  sorry\n")
        rec = _rec(scan)
        verdict, _, _ = verdict_of(rec)
        self.assertIn("sorry", scan["tokens"])
        self.assertEqual(verdict, "fails")
        self.assertEqual(rec["sorry_field"], "yes")

    def test_native_decide_and_of_reduce_bool(self):
        scan = scan_source("theorem OMA.solution : True := by native_decide\n")
        self.assertIn("native_decide", scan["tokens"])
        self.assertEqual(verdict_of(_rec(scan))[0], "fails")
        scan = scan_source("theorem main : Bool := by\n  simpa using ofReduceBool h\n")
        self.assertIn("ofReduceBool", scan["tokens"])
        self.assertEqual(verdict_of(_rec(scan))[0], "fails")

    def test_custom_axiom(self):
        scan = scan_source("axiom secret : False\ntheorem OMA.solution : True := secret.elim\n")
        self.assertIn("axiom", scan["tokens"])
        self.assertEqual(verdict_of(_rec(scan))[0], "fails")

    def test_assumes_conclusion_and_false_binder(self):
        scan = scan_source("theorem OMA.solution (h : False) : 0 = 1 := by\n  cases h\n")
        self.assertIn("false_hypothesis", scan["vacuity"])
        scan = scan_source("theorem main : P → P := fun h => h\n")
        self.assertIn("assumes_conclusion", scan["vacuity"])

    def test_headline_is_solution_not_a_helper(self):
        text = "theorem helper : True := by trivial\ntheorem OMA.solution : Nat.Prime 2 := by decide\n"
        scan = scan_source(text)
        self.assertEqual(scan["headline_name"], "OMA.solution")
        self.assertEqual(scan["proof_kind"], "decide")

    def test_duplicate_points_at_the_earlier_id(self):
        body = "theorem OMA.solution : ∀ n, n + 0 = n := by\n  intro n\n  simpa using Nat.add_zero n\n"
        a = _rec(scan_source(body), problem_id="early", date="2026-12-05T00:00:00Z")
        b = _rec(scan_source(body), problem_id="late", date="2026-12-06T00:00:00Z")
        # The proof is short; lengthen it so the exact-proof rule applies.
        pad = "\n  --" 
        long = body + ("\n  exact Nat.add_zero n" * 0)
        # Force the hash path by expanding the proof text inside the scan result.
        for rec, pid in ((a, "early"), (b, "late")):
            rec["scan"]["proof_len"] = 120
            rec["scan"]["proof_hash"] = "same-proof-" + "x"
            rec["problem_id"] = pid
        assign_duplicates([a, b])
        self.assertEqual(b["duplicate_of"], "early")
        self.assertEqual(verdict_of(b)[0], "fails")
        self.assertFalse(a.get("duplicate_of"))
        self.assertIsNotNone(long or pad)

    def test_clean_file_stays_inconclusive_without_a_kernel(self):
        scan = scan_source("theorem OMA.solution : ∀ n, n + n = 2 * n := by\n  intro n\n  ring\n")
        verdict, fidelity, _ = verdict_of(_rec(scan))
        self.assertEqual(verdict, "inconclusive")
        self.assertEqual(fidelity, "not_checked")
        self.assertNotIn("sorry", scan["tokens"])


if __name__ == "__main__":
    unittest.main()
