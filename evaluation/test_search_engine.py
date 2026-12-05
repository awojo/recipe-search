import csv
import math
import tempfile
import unittest
from pathlib import Path

from src.evaluation_loader import load_qrels, load_queries
from src.judging_sheet import pool_results, write_sheet
from src.run_experiments import build_engine, load_configurations, parse_flag
from src.sample_dataset import reservoir_sample
from src.search_engine import RANKINGS, SearchEngine
from src.text_processing import Analyzer


def recipe(recipe_id, title, *ingredients, directions=()):
    return {
        "recipe_id": recipe_id,
        "title": title,
        "ingredients": list(ingredients),
        "directions": list(directions),
        "link": "",
    }


RECIPES = [
    recipe("10", "Garlic Pasta", "2 cloves garlic, minced", "1 lb. pasta"),
    recipe("20", "Tomato Soup", "4 tomatoes, diced", "1 onion"),
    recipe("30", "Plain Rice", "1 c. rice", "2 c. water"),
    recipe("40", "Rice and Tomato", "1 c. rice", "1 tomato"),
]


def result_ids(engine, query, k=10):
    return [found["recipe_id"] for found, _ in engine.search(query, k)]


class TestAnalyzer(unittest.TestCase):

    def test_whitespace_keeps_punctuation(self):
        self.assertEqual(
            Analyzer("whitespace").analyze("1/2 c. Onion, low-fat"),
            ["1/2", "c.", "onion,", "low-fat"],
        )

    def test_regex_keeps_words_only(self):
        self.assertEqual(
            Analyzer("regex").analyze("1/2 c. Onion, low-fat"),
            ["c", "onion", "low", "fat"],
        )

    def test_normalization(self):
        self.assertEqual(
            Analyzer("regex").analyze("Jalapeño baker’s"),
            ["jalapeno", "baker's"],
        )

    def test_stemming_joins_plurals(self):
        analyzer = Analyzer(stemming=True)
        self.assertEqual(analyzer.analyze("tomatoes"), analyzer.analyze("tomato"))

    def test_stopwords(self):
        text = "chicken with the rice"
        self.assertEqual(
            Analyzer(remove_stopwords=True).analyze(text), ["chicken", "rice"]
        )
        self.assertEqual(len(Analyzer().analyze(text)), 4)

    def test_unknown_tokenizer(self):
        with self.assertRaises(ValueError):
            Analyzer("unknown")


class TestSearchEngine(unittest.TestCase):

    def test_best_match_first(self):
        for ranking in RANKINGS:
            with self.subTest(ranking=ranking):
                engine = SearchEngine(RECIPES, ranking=ranking)
                self.assertEqual(result_ids(engine, "garlic pasta"), ["10"])
                self.assertEqual(result_ids(engine, "rice tomato")[0], "40")

    # The by-hand tests count the title once to keep the arithmetic simple.

    def test_tf_score_by_hand(self):
        recipes = [recipe("1", "egg", "egg", "milk"), recipe("2", "flour")]
        engine = SearchEngine(recipes, ranking="tf", title_weight=1)
        (_, score), = engine.search("egg")

        # Weights are egg = 1 + ln 2 and milk = 1.
        egg = 1 + math.log(2)
        self.assertAlmostEqual(score, egg / math.sqrt(egg ** 2 + 1))

    def test_tfidf_score_by_hand(self):
        recipes = [
            recipe("1", "egg", "milk"),
            recipe("2", "milk"),
            recipe("3", "flour"),
        ]
        engine = SearchEngine(recipes, ranking="tfidf", title_weight=1)
        (_, score), = engine.search("egg")

        egg, milk = math.log(3 / 1), math.log(3 / 2)
        self.assertAlmostEqual(score, egg / math.sqrt(egg ** 2 + milk ** 2))

    def test_bm25_score_by_hand(self):
        recipes = [recipe("1", "egg", "milk"), recipe("2", "flour", "salt")]
        engine = SearchEngine(recipes, ranking="bm25", title_weight=1)
        (_, score), = engine.search("egg")

        # tf = 1 at average length, so the tf part is 1 and only IDF remains.
        self.assertAlmostEqual(score, math.log(1 + 1.5 / 1.5))

    def test_title_weight(self):
        # "soup" names the first dish but only appears in two ingredient
        # lines of the second.
        soup = recipe("1", "Chicken Soup", "1 chicken", "2 carrots", "3 c. water")
        casserole = recipe(
            "2", "Chicken Casserole", "1 chicken",
            "1 can cream of chicken soup", "1 can tomato soup",
        )
        corpus = [soup, casserole, RECIPES[2]]

        for ranking in RANKINGS:
            with self.subTest(ranking=ranking):
                weighted = SearchEngine(corpus, ranking=ranking)
                self.assertEqual(result_ids(weighted, "soup")[0], "1")

        # Without the weight, two ingredient mentions beat one title mention.
        for ranking in ("tf", "bm25"):
            with self.subTest(ranking=ranking, title_weight=1):
                unweighted = SearchEngine(corpus, ranking=ranking, title_weight=1)
                self.assertEqual(result_ids(unweighted, "soup")[0], "2")

    def test_directions_are_searched(self):
        roast = recipe(
            "1", "Pork Roast", "1 pork roast",
            directions=["Cook in a slow cooker for 8 hours."],
        )
        engine = SearchEngine([roast, *RECIPES])
        self.assertEqual(result_ids(engine, "slow cooker"), ["1"])
        self.assertEqual(engine.matched_ingredients("slow cooker", roast), [])

    def test_stemming_finds_plural(self):
        plain = SearchEngine(RECIPES, Analyzer())
        stemmed = SearchEngine(RECIPES, Analyzer(stemming=True))
        self.assertEqual(result_ids(plain, "onions"), [])
        self.assertEqual(result_ids(stemmed, "onions"), ["20"])

    def test_ties_keep_document_order(self):
        recipes = [recipe(str(n), "egg", "milk") for n in range(5)]
        recipes.append(recipe("5", "flour"))
        for ranking in RANKINGS:
            with self.subTest(ranking=ranking):
                engine = SearchEngine(recipes, ranking=ranking)
                self.assertEqual(result_ids(engine, "egg", k=3), ["0", "1", "2"])

    def test_no_match(self):
        for ranking in RANKINGS:
            with self.subTest(ranking=ranking):
                engine = SearchEngine(RECIPES, ranking=ranking)
                self.assertEqual(engine.search("zzz"), [])
                self.assertEqual(engine.search(""), [])

    def test_invalid_k(self):
        with self.assertRaises(ValueError):
            SearchEngine(RECIPES).search("rice", k=0)

    def test_term_in_every_recipe(self):
        recipes = [recipe("1", "salt"), recipe("2", "salt")]
        self.assertEqual(SearchEngine(recipes, ranking="tfidf").search("salt"), [])

    def test_matched_ingredients(self):
        engine = SearchEngine(RECIPES)
        self.assertEqual(
            engine.matched_ingredients("garlic", RECIPES[0]),
            ["2 cloves garlic, minced"],
        )

    def test_matched_ingredients_ignores_stopwords(self):
        dish = recipe("1", "Chicken", "1 chicken", "salt and pepper")
        engine = SearchEngine([dish, RECIPES[2]])
        self.assertEqual(
            engine.matched_ingredients("chicken and rice", dish), ["1 chicken"]
        )

    def test_unknown_ranking(self):
        with self.assertRaises(ValueError):
            SearchEngine(RECIPES, ranking="unknown")


class TestExperimentHelpers(unittest.TestCase):

    def test_sample_is_reproducible(self):
        first = reservoir_sample(range(1000), 50, seed=1)
        self.assertEqual(first, reservoir_sample(range(1000), 50, seed=1))
        self.assertNotEqual(first, reservoir_sample(range(1000), 50, seed=2))
        self.assertEqual(len(set(first)), 50)

    def test_parse_flag(self):
        self.assertTrue(parse_flag("true"))
        self.assertFalse(parse_flag("false"))
        self.assertTrue(parse_flag("TRUE"))
        with self.assertRaises(ValueError):
            parse_flag("yes")

    def test_project_configurations_are_valid(self):
        path = Path(__file__).parent.parent / "experiments" / "configurations.csv"
        configurations = load_configurations(path)

        ids = [config["experiment_id"] for config in configurations]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertIn("bm25", {config["ranking"] for config in configurations})

        for config in configurations:
            with self.subTest(experiment=config["experiment_id"]):
                build_engine(RECIPES, config)

    def test_load_queries_saved_by_excel(self):
        # Excel's "CSV UTF-8" format starts the file with a byte order mark.
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "queries.csv"
            path.write_text("query_id,query\nQ01,rice\n", encoding="utf-8-sig")
            self.assertEqual(load_queries(path), {"Q01": "rice"})


class TestJudgingSheet(unittest.TestCase):

    def setUp(self):
        # Only the stemmed engine matches "onions", so the top 2 differ.
        self.engines = [
            SearchEngine(RECIPES, Analyzer()),
            SearchEngine(RECIPES, Analyzer(stemming=True)),
        ]
        self.queries = {"Q1": "onions rice", "Q2": "garlic"}

    def test_pool_lists_each_recipe_once(self):
        pool = pool_results(self.engines, self.queries, k=2)
        found = [(query_id, item["recipe_id"]) for query_id, _, item in pool]

        expected = set()
        for query_id, query in self.queries.items():
            for engine in self.engines:
                expected.update(
                    (query_id, recipe_id) for recipe_id in result_ids(engine, query, 2)
                )

        self.assertEqual(len(found), len(set(found)))
        self.assertEqual(set(found), expected)
        # Q1: plain finds 40 and 30, stemmed finds 20 and 40.
        self.assertEqual(sum(query_id == "Q1" for query_id, _ in found), 3)

    def test_pool_sorted_by_recipe_id(self):
        pool = pool_results(self.engines, {"Q1": "onions rice"}, k=10)
        ids = [int(item["recipe_id"]) for _, _, item in pool]
        self.assertEqual(ids, sorted(ids))

    def test_judged_sheet_loads_as_qrels(self):
        pool = pool_results(self.engines, self.queries, k=2)

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sheet.csv"
            write_sheet(path, pool)

            with open(path, encoding="utf-8-sig", newline="") as file:
                rows = list(csv.DictReader(file))

            self.assertEqual(len(rows), len(pool))
            self.assertEqual(rows[0]["relevance"], "")

            for row in rows:
                row["relevance"] = "1"

            with open(path, "w", encoding="utf-8-sig", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)

            judgments = load_qrels(path)

        self.assertEqual(sum(len(found) for found in judgments.values()), len(pool))

    def test_sheet_keeps_ingredient_lines(self):
        pool = [("Q1", "garlic", RECIPES[0])]

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sheet.csv"
            write_sheet(path, pool)
            with open(path, encoding="utf-8-sig", newline="") as file:
                row = next(csv.DictReader(file))

        self.assertEqual(row["ingredients"].splitlines(), RECIPES[0]["ingredients"])


if __name__ == "__main__":
    unittest.main()
