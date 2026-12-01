import unittest

from src.evaluate import evaluate


class TestEvaluationRunner(unittest.TestCase):

    def setUp(self):
        self.queries = {"Q1": "chicken", "Q2": "rice"}
        self.judgments = {
            "Q1": {"101": 2},
            "Q2": {"201": 1},
        }

    def test_perfect_rankings(self):
        rankings = {"Q1": ["101"], "Q2": ["201"]}
        results, summary = evaluate(
            self.queries, self.judgments, rankings, k=1
        )

        self.assertEqual(len(results), 2)
        self.assertEqual(summary["P@1"], 1.0)
        self.assertEqual(summary["NDCG@1"], 1.0)
        self.assertEqual(summary["MRR@1"], 1.0)

    def test_missing_results(self):
        rankings = {"Q1": ["101"]}
        _, summary = evaluate(
            self.queries, self.judgments, rankings, k=1
        )

        self.assertEqual(summary["P@1"], 0.5)
        self.assertEqual(summary["NDCG@1"], 0.5)
        self.assertEqual(summary["MRR@1"], 0.5)

    def test_missing_judgments(self):
        with self.assertRaises(ValueError):
            evaluate(self.queries, {"Q1": {"101": 2}}, {})

    def test_unknown_query(self):
        with self.assertRaises(ValueError):
            evaluate(
                self.queries, self.judgments, {"Q3": ["101"]}
            )

    def test_invalid_k(self):
        with self.assertRaises(ValueError):
            evaluate(self.queries, self.judgments, {}, k=0)


if __name__ == "__main__":
    unittest.main()
