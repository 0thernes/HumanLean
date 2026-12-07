"""Detectors for the faddat corpus. No checkout and no kernel."""

import unittest

from humanlean.faddat_audit import (
    analyze_text,
    contradictory_bounds,
    degenerate_countermodel,
)


class BoundTests(unittest.TestCase):
    def test_impossible_range(self):
        text = "∀ n : ℕ, n ≤ 100 → 640 ≤ n → ∃ k : ℕ, True"
        self.assertIn("n needs", contradictory_bounds(text))

    def test_possible_range_is_quiet(self):
        text = "∀ n : ℕ, 1 ≤ n → n ≤ 100 → P n"
        self.assertEqual(contradictory_bounds(text), "")

    def test_open_unit_interval_is_not_empty(self):
        text = "∀ p : ℝ, 0 < p → p < 1 → entropy p"
        self.assertEqual(contradictory_bounds(text), "")

    def test_strict_lower_against_inclusive_upper(self):
        text = "∀ p : ℝ, 0 < p → p ≤ 0 → P p"
        self.assertIn("p needs", contradictory_bounds(text))

    def test_quotient_is_not_a_second_bound(self):
        text = "∀ η : ℝ, 0 ≤ η → η < 1 / (L : ℝ) → P η"
        self.assertEqual(contradictory_bounds(text), "")


class ShapeTests(unittest.TestCase):
    def test_decide_on_a_pending_claim_is_a_numeric_solution(self):
        proof = "theorem OMA.solution : type_of% @OMA.S_mo_1.main := by decide\n"
        info = analyze_text(proof, "", "pending")
        self.assertIn("numeric_as_solution", info["tags"])

    def test_decide_on_a_step_is_not_that_tag(self):
        proof = "theorem OMA.solution : H1 := by decide\n"
        info = analyze_text(proof, "", "step")
        self.assertNotIn("numeric_as_solution", info["tags"])

    def test_commented_sorry_is_not_a_hit(self):
        proof = "-- sorry\ntheorem OMA.solution : True := by\n  intro h\n  exact h\n"
        info = analyze_text(proof, "", "pending")
        self.assertNotIn("sorry", info["tags"])

    def test_real_sinf_empty_fails_closed(self):
        proof = (
            "theorem OMA.solution : True := by\n"
            "  rw [Real.sInf_empty]\n"
        )
        info = analyze_text(proof, "", "pending")
        self.assertIn("real_sinf_empty", info["tags"])

    def test_degenerate_disproof(self):
        body = (
            "intro h\n"
            "  obtain ⟨s, hs, _⟩ := h ⟨Unit, fun _ => True, fun _ _ => False⟩ ()\n"
            "    ⟨trivial, trivial, trivial⟩\n"
            "  exact hs\n"
        )
        self.assertTrue(degenerate_countermodel("disproof", body))
        self.assertFalse(degenerate_countermodel("solution", body))

    def test_false_hypothesis(self):
        statement = "theorem main (h : False) : RiemannHypothesis := by sorry\n"
        info = analyze_text("theorem OMA.solution : True := by\n  exact trivial\n", statement, "pending")
        self.assertIn("hyp_false", info["tags"])


if __name__ == "__main__":
    unittest.main()
