import unittest

from humanlean.claimmap import ids_from_subject, outcome_of


class ClaimMapTests(unittest.TestCase):
    def test_bare_subject(self):
        pr, ids = ids_from_subject("Erdos602.erdos_602 (#43816)")
        self.assertEqual(pr, 43816)
        self.assertEqual(ids, ["Erdos602.erdos_602"])

    def test_shorter_proof_uses_the_first_id(self):
        pr, ids = ids_from_subject("oeis-a224186 shorter proof (#218547)")
        self.assertEqual(pr, 218547)
        self.assertEqual(ids, ["oeis-a224186"])

    def test_explicit_path(self):
        pr, ids = ids_from_subject("proofs/mo-478801.lean (#205752)")
        self.assertEqual(ids, ["mo-478801"])
        self.assertEqual(pr, 205752)

    def test_site_batch_is_not_a_file(self):
        pr, ids = ids_from_subject("[site] 6 files (claim c202612071004581481716534)")
        self.assertIsNone(pr)
        self.assertEqual(ids, [])

    def test_confirmed_open_problem_is_outcome_open(self):
        self.assertEqual(outcome_of("open", "confirmed"), "open")
        self.assertEqual(outcome_of("open", "misstated"), "misstated")
        self.assertEqual(outcome_of("open", None), "pending")
        self.assertEqual(outcome_of(None, None), "step")


if __name__ == "__main__":
    unittest.main()
