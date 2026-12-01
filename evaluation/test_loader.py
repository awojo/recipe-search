import unittest
from pathlib import Path

from src.evaluation_loader import (
    load_queries,
    load_qrels,
    load_rankings,
)

FIXTURES = Path(__file__).parent / "fixtures"


class TestEvaluationLoader(unittest.TestCase):

    def test_queries(self):
        queries = load_queries(FIXTURES / "queries.csv")
        self.assertEqual(len(queries), 2)
        self.assertEqual(queries["Q001"], "chicken rice garlic")

    def test_qrels(self):
        judgments = load_qrels(FIXTURES / "qrels.csv")
        self.assertEqual(judgments["Q001"]["101"], 2)
        self.assertEqual(judgments["Q001"]["205"], 1)
        self.assertEqual(judgments["Q001"]["310"], 0)

    def test_rankings(self):
        rankings = load_rankings(FIXTURES / "rankings.csv")
        self.assertEqual(rankings["Q001"], ["101", "310", "205"])
        self.assertEqual(rankings["Q002"], ["502", "401"])


if __name__ == "__main__":
    unittest.main()
