import unittest
import math

from src.evaluation_metrics import (
    precision_at_k,
    dcg_at_k,
    ndcg_at_k,
    reciprocal_rank,
    mean_reciprocal_rank,
)


class TestEvaluationMetrics(unittest.TestCase):

    def setUp(self):
        self.relevance = {"A": 2, "B": 1, "C": 0}

    def test_precision(self):
        self.assertAlmostEqual(
            precision_at_k(["A", "C", "B"], self.relevance, 3),
            2 / 3
        )

    def test_precision_fewer_results(self):
        self.assertEqual(
            precision_at_k(["A", "B"], self.relevance, 10),
            0.2
        )

    def test_dcg(self):
        expected = 3 + 1 / math.log2(3)
        self.assertAlmostEqual(dcg_at_k([2, 1, 0], 3), expected)

    def test_ndcg_perfect(self):
        self.assertAlmostEqual(
            ndcg_at_k(["A", "B", "C"], self.relevance, 3),
            1.0
        )

    def test_ndcg_imperfect(self):
        expected = (1 + 3 / math.log2(3)) / (
            3 + 1 / math.log2(3)
        )
        self.assertAlmostEqual(
            ndcg_at_k(["B", "A", "C"], self.relevance, 3),
            expected
        )

    def test_ndcg_no_relevant(self):
        self.assertEqual(ndcg_at_k(["C"], {"C": 0}), 0.0)

    def test_reciprocal_rank(self):
        self.assertEqual(
            reciprocal_rank(["C", "A", "B"], self.relevance),
            0.5
        )

    def test_mrr(self):
        rankings = {
            "q1": ["A", "C"],
            "q2": ["C", "B"]
        }
        judgments = {
            "q1": self.relevance,
            "q2": self.relevance
        }
        self.assertEqual(
            mean_reciprocal_rank(rankings, judgments),
            0.75
        )

    def test_empty_results(self):
        self.assertEqual(precision_at_k([], self.relevance), 0.0)
        self.assertEqual(ndcg_at_k([], self.relevance), 0.0)
        self.assertEqual(reciprocal_rank([], self.relevance), 0.0)


if __name__ == "__main__":
    unittest.main()
