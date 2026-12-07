import unittest
from pathlib import Path

from web.app import app


ROOT = Path(__file__).resolve().parents[1]


class TestWebApplication(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        cls.client = app.test_client()

    def test_homepage(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_stylesheet(self):
        with self.client.get("/static/css/style.css") as response:
            self.assertEqual(response.status_code, 200)

    def test_javascript(self):
        with self.client.get("/static/js/app.js") as response:
            self.assertEqual(response.status_code, 200)

    def test_health(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)

    def test_configurations(self):
        response = self.client.get("/api/configurations")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json), 6)

    def test_empty_query(self):
        response = self.client.post("/api/search", json={
            "query": "",
            "k": 10
        })
        self.assertEqual(response.status_code, 400)

    def test_invalid_ranking(self):
        response = self.client.post("/api/search", json={
            "query": "chicken",
            "ranking": "invalid"
        })
        self.assertEqual(response.status_code, 400)

    @unittest.skipUnless(
        (ROOT / "data/recipes_sample.csv").exists(),
        "Local recipe dataset required"
    )
    def test_bm25_search(self):
        response = self.client.post("/api/search", json={
            "query": "chicken soup",
            "ranking": "bm25",
            "tokenizer": "regex",
            "stemming": False,
            "remove_stopwords": False,
            "k": 10
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["corpus_size"], 10000)
        self.assertEqual(len(response.json["results"]), 10)

    @unittest.skipUnless(
        (ROOT / "data/recipes_sample.csv").exists(),
        "Local recipe dataset required"
    )
    def test_configuration_comparison(self):
        response = self.client.post("/api/compare", json={
            "query": "buttermilk pancakes",
            "configurations": ["E01", "E06"],
            "k": 10
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json["comparisons"]), 2)

        for comparison in response.json["comparisons"]:
            self.assertEqual(len(comparison["results"]), 10)

    def test_evaluation_dashboard(self):
        response = self.client.get("/api/evaluation")
        self.assertEqual(response.status_code, 200)

        data = response.json

        self.assertEqual(len(data["summary"]), 6)
        self.assertEqual(len(data["queries"]), 30)

        for rows in data["per_query"].values():
            self.assertEqual(len(rows), 30)

    def test_q5_metrics(self):
        response = self.client.get("/api/evaluation")
        self.assertEqual(response.status_code, 200)

        data = response.json["per_query"]

        expected = {
            "E01": (0.4, 0.4146024846865027, 0.5),
            "E06": (0.9, 1.0, 1.0)
        }

        for config, values in expected.items():
            row = next(
                row for row in data[config]
                if row["query_id"] == "Q5"
            )

            for metric, value in zip(
                ("precision", "ndcg", "reciprocal_rank"),
                values
            ):
                self.assertAlmostEqual(float(row[metric]), value)

    @unittest.skipUnless(
        (ROOT / "data/recipes_sample.csv").exists(),
        "Local recipe dataset required"
    )
    def test_query_relevance_inspection(self):
        response = self.client.get("/api/evaluation/query/Q5")
        self.assertEqual(response.status_code, 200)

        comparisons = response.json["comparisons"]
        self.assertEqual(len(comparisons), 6)

        for comparison in comparisons:
            self.assertEqual(len(comparison["results"]), 10)

            for recipe in comparison["results"]:
                self.assertIn(recipe["relevance"], (0, 1))

        expected = {"E01": 4, "E06": 9}

        for comparison in comparisons:
            config = comparison["experiment_id"]

            if config in expected:
                count = sum(
                    recipe["relevance"]
                    for recipe in comparison["results"]
                )
                self.assertEqual(count, expected[config])


if __name__ == "__main__":
    unittest.main()
