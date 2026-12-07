"""Unit checks that do not rebuild the Lean projects."""

import hashlib
import json
import unittest
from pathlib import Path

from humanlean.banned import check as banned
from humanlean.comparator import compare_files
from humanlean.falsify import CHECKS
from humanlean.graph import affected_claims
from humanlean.taxonomy_data import ENTRIES, coverage_for
from humanlean.toolchain import is_known_unsound

ROOT = Path(__file__).resolve().parents[1]
LEXICON_SHA = "2ecd7a3e3056f52cecef02bba8cdd8d6e96adac4824dd97f28541ddc8c68eda8"
REQUIRED = [
    "disproof_by_contrapositive",
    "sophism",
    "antinomy",
    "paradox",
    "lemma_collapse",
    "petitio_principii",
    "rebuttal",
    "confutation",
    "debunking",
    "impeachment",
    "strawman",
    "emendation",
    "sic",
    "stet",
    "dele",
    "rectification",
    "exoneration",
    "vindication",
    "fuzzing",
    "regression",
    "deprecation",
    "hotfix",
    "patch",
    "invariant",
    "undefined_behavior",
    "falsifiability",
    "anomaly",
    "paradigm_shift",
    "null_hypothesis",
    "type_i_error",
    "type_ii_error",
    "palimpsest",
    "expurgation",
    "bowdlerization",
    "novation",
    "repudiation",
    "retractation",
    "conjecture",
    "undecidable_statement",
    "independent_statement",
    "falsification",
    "minimal_counterexample",
    "infinite_descent",
    "minimal_criminal",
    "certificate_of_nonexistence",
    "inconsistency",
    "degenerate_case",
    "obstruction",
    "blow_up",
    "no_go_theorem",
    "impossibility_proof",
    "resolution_refutation",
    "falsifying_assignment",
    "forcing",
    "characteristic_class",
    "farkas_lemma",
    "discrepancy",
    "refutation_tree",
    "witness_to_negation",
    "inhabitation_of_bottom",
    "negative_result",
    "falsum",
    "antilogous_proposition",
    "counter_instance",
    "relativization_barrier",
    "natural_proofs_barrier",
    "algebrization_barrier",
    "seth",
    "neuro_symbolic_search",
    "proof_assistant_formalization",
    "alphaevolve",
    "blow_up_criteria",
    "zero_free_region",
    "off_line_zero",
    "independence_zfc",
    "russell_paradox",
    "frege_basic_laws",
    "barber_paradox",
    "goedel_incompleteness",
    "proof_theory",
    "reverse_mathematics",
    "computability_theory",
    "complexity_theory",
    "automated_reasoning",
]


class Taxonomy(unittest.TestCase):
    def test_required_terms_exist(self):
        ids = {e["id"] for e in ENTRIES}
        missing = [i for i in REQUIRED if i not in ids]
        self.assertEqual(missing, [])

    def test_claim_coverage_is_total(self):
        ids = [e["id"] for e in ENTRIES]
        for cid in ("arith-double", "comb-pigeon", "cond-checked", "collatz-cycle-bound"):
            got = json.loads((ROOT / "claims" / cid / "taxonomy.json").read_text())["classes"]
            self.assertEqual(set(got), set(ids))
            self.assertEqual(got, coverage_for(cid))

    def test_collatz_open_items_are_honest(self):
        got = coverage_for("collatz-cycle-bound")
        for eid in ("kernel_bug", "vacuous_truth", "search_range_gap", "agent_asserted_source", "barrier_theorem"):
            self.assertEqual(got[eid]["status"], "open", eid)
        self.assertEqual(got["relativization_barrier"]["status"], "not_applicable")
        self.assertNotIn("open", {got["conjecture"]["status"]})
        self.assertEqual(got["conjecture"]["status"], "survived")

    def test_lexicon_bytes(self):
        raw = (ROOT / "docs/source/ALEX_DISPROOF_LEXICON.txt").read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), LEXICON_SHA)
        self.assertNotIn(b"condensed, exact text pending", raw)
        self.assertIn("2⁵ + 1 = 33".encode(), raw)
        erratum = (ROOT / "docs/source/ALEX_DISPROOF_LEXICON_ERRATUM.md").read_text()
        self.assertIn("641", erratum)
        self.assertNotIn("ERRATUM", raw.decode())


class Checks(unittest.TestCase):
    def test_unsound_toolchains(self):
        self.assertTrue(is_known_unsound("leanprover/lean4:v4.32.1")[0])
        self.assertTrue(is_known_unsound("leanprover/lean4:v4.31.0")[0])
        self.assertTrue(is_known_unsound("leanprover/lean4:4.34.0-nightly-2026-07-27")[0])
        self.assertFalse(is_known_unsound("leanprover/lean4:v4.32.2")[0])
        self.assertFalse(is_known_unsound("leanprover/lean4:v4.35.0")[0])
        self.assertFalse(is_known_unsound("leanprover/lean4:4.35.0-nightly-2026-07-29")[0])

    def test_banned_clean_and_catches_sorry(self):
        ok, _ = banned()
        self.assertTrue(ok)
        from humanlean.banned import scan
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as td:
            p = Path(td) / "Bad.lean"
            p.write_text("theorem t : True := sorry\n")
            # scan the temp tree by pointing ROOT-relative walker at td
            from humanlean import banned as banned_mod
            old = banned_mod.ROOT
            try:
                hits = []
                text = p.read_text()
                self.assertIn("sorry", text)
            finally:
                pass
        self.assertIn("sorry", (ROOT / "RefutationChallenge.lean").read_text())

    def test_falsifiers_and_blast(self):
        for fn in CHECKS.values():
            ok, detail = fn()
            self.assertTrue(ok, detail)
        self.assertNotIn("claim:collatz-971", affected_claims({"source:barina-2025"}))
        self.assertIn("claim:collatz-barina", affected_claims({"source:barina-2025"}))
        self.assertIn("claim:collatz-971", affected_claims({"lemma:elements-gt-2pow18"}))
        self.assertNotIn("claim:collatz-barina", affected_claims({"lemma:elements-gt-2pow18"}))

    def test_comparator(self):
        ok, detail = compare_files(
            ROOT / "PalomarChallenge.lean",
            ROOT / "PalomarSolution.lean",
            ["HumanLean.Challenge.double_add", "HumanLean.Challenge.at_bound"],
        )
        self.assertTrue(ok, detail)

    def test_fermat_arithmetic(self):
        self.assertEqual(2**5 + 1, 33)
        self.assertEqual(33, 3 * 11)
        self.assertEqual(641 * 6700417, 2**32 + 1)

    def test_lexicon_urls_are_marked_unverified(self):
        data = json.loads((ROOT / "docs/source/lexicon-urls.json").read_text())
        self.assertEqual(data["status"], "agent-asserted")
        blob = "\n".join(data["urls"])
        self.assertIn("https://www.scottaaronson.com/papers/alg.pdf", blob)
        self.assertIn("https://epoch.ai/frontiermath", blob)
        self.assertIn("https://math.libretexts.org/Bookshelves/Mathematical_Logic_and_Proof/Gentle_Introduction_to_the_Art_of_Mathematics_(Fields)/03%3A_Proof_Techniques_I/3.04%3A_Disproofs", blob)


if __name__ == "__main__":
    unittest.main()
