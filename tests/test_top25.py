import unittest

from humanlean.top25 import SEED, select_rows


class Top25SelectTests(unittest.TestCase):
    def test_seed_is_recorded(self):
        self.assertEqual(SEED, 20261207)

    def test_small_user_is_fully_kept_and_priority_comes_first(self):
        rows = []
        for i in range(5):
            rows.append({
                "claimant": "ada",
                "problem_id": f"oeis-a{i}",
                "front": "OEIS",
                "lean_path": f"proofs/oeis-a{i}.lean",
                "review_routine": "True",
            })
        rows.append({
            "claimant": "ada",
            "problem_id": "mo-1",
            "front": "MathOverflow",
            "lean_path": "proofs/mo-1.lean",
            "review_routine": "False",
        })
        picked = select_rows(rows)
        self.assertEqual(len(picked), 6)
        self.assertEqual(picked[0]["problem_id"], "mo-1")
        self.assertEqual(picked[0]["_why"], "priority")

    def test_sample_is_stable(self):
        rows = []
        for i in range(30):
            rows.append({
                "claimant": "bea",
                "problem_id": f"oeis-b{i:02d}",
                "front": "OEIS",
                "lean_path": f"proofs/oeis-b{i:02d}.lean",
                "review_routine": "True",
            })
        first = [row["problem_id"] for row in select_rows(rows)]
        second = [row["problem_id"] for row in select_rows(rows)]
        self.assertEqual(first, second)
        self.assertEqual(len(first), 20)


if __name__ == "__main__":
    unittest.main()
