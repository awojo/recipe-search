import csv
import os
from functools import lru_cache
from pathlib import Path
from threading import RLock
from time import perf_counter

from flask import Flask, jsonify, render_template, request

from src.search_engine import SearchEngine, load_recipes
from src.text_processing import Analyzer
from src.sample_dataset import SAMPLE_PATH

ROOT = Path(__file__).resolve().parents[1]

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16384

ENGINE_LOCK = RLock()


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


@lru_cache(maxsize=1)
def get_recipes():
    if not Path(SAMPLE_PATH).exists():
        raise FileNotFoundError(
            "Recipe sample missing. Run python -m src.sample_dataset."
        )

    return load_recipes(SAMPLE_PATH)


@lru_cache(maxsize=4)
def get_engine(tokenizer, stemming, remove_stopwords, ranking):
    analyzer = Analyzer(
        tokenizer,
        stemming,
        remove_stopwords
    )

    return SearchEngine(
        get_recipes(),
        analyzer,
        ranking
    )


def parse_settings(data):
    tokenizer = data.get("tokenizer", "regex")
    ranking = data.get("ranking", "bm25")
    stemming = data.get("stemming", False)
    remove_stopwords = data.get("remove_stopwords", False)
    k = data.get("k", 10)

    if tokenizer not in ("regex", "whitespace"):
        raise ValueError("Invalid tokenizer.")

    if ranking not in ("tf", "tfidf", "bm25"):
        raise ValueError("Invalid ranking method.")

    if type(stemming) is not bool:
        raise ValueError("Stemming must be true or false.")

    if type(remove_stopwords) is not bool:
        raise ValueError("Stopword removal must be true or false.")

    if type(k) is not int or not 1 <= k <= 50:
        raise ValueError("Result count must be between 1 and 50.")

    return {
        "tokenizer": tokenizer,
        "ranking": ranking,
        "stemming": stemming,
        "remove_stopwords": remove_stopwords,
        "k": k
    }


def parse_query(data):
    query = data.get("query", "")

    if not isinstance(query, str):
        raise ValueError("Query must be text.")

    query = query.strip()

    if not query:
        raise ValueError("Enter a search query.")

    if len(query) > 300:
        raise ValueError("Query must not exceed 300 characters.")

    return query


def search_recipes(query, settings):
    started = perf_counter()

    with ENGINE_LOCK:
        engine = get_engine(
            settings["tokenizer"],
            settings["stemming"],
            settings["remove_stopwords"],
            settings["ranking"]
        )

    ready = perf_counter()

    results = engine.search(query, settings["k"])

    recipes = []

    for rank, (recipe, score) in enumerate(results, start=1):
        recipes.append({
            "rank": rank,
            "recipe_id": recipe["recipe_id"],
            "title": recipe["title"],
            "ingredients": recipe["ingredients"],
            "directions": recipe["directions"],
            "matched_ingredients": engine.matched_ingredients(
                query, recipe
            ),
            "score": round(score, 6)
        })

    finished = perf_counter()

    return {
        "query": query,
        "settings": settings,
        "results": recipes,
        "result_count": len(recipes),
        "corpus_size": len(engine.recipes),
        "vocabulary_size": len(engine.postings),
        "index_setup_ms": round((ready - started) * 1000, 2),
        "search_ms": round((finished - ready) * 1000, 2)
    }


@app.errorhandler(ValueError)
def invalid_request(error):
    return jsonify({"error": str(error)}), 400


@app.errorhandler(FileNotFoundError)
def missing_file(error):
    return jsonify({
        "error": "A required local project file is missing."
    }), 503


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "dataset_available": Path(SAMPLE_PATH).exists(),
        "evaluation_available": (
            ROOT / "results" / "comparison.csv"
        ).exists()
    })


@app.post("/api/search")
def search():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object.")

    query = parse_query(data)
    settings = parse_settings(data)

    return jsonify(search_recipes(query, settings))


@app.get("/api/configurations")
def configurations():
    rows = read_csv(
        ROOT / "experiments" / "configurations.csv"
    )

    return jsonify(rows)


@app.post("/api/compare")
def compare():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object.")

    query = parse_query(data)

    selected = data.get("configurations", ["E01", "E06"])

    if (
        not isinstance(selected, list)
        or not 2 <= len(selected) <= 3
        or not all(isinstance(item, str) for item in selected)
        or len(set(selected)) != len(selected)
    ):
        raise ValueError(
            "Select two or three distinct configurations."
        )

    configs = {
        row["experiment_id"]: row
        for row in read_csv(
            ROOT / "experiments" / "configurations.csv"
        )
    }

    comparisons = []

    for config_id in selected:
        if config_id not in configs:
            raise ValueError("Unknown configuration.")

        config = configs[config_id]

        settings = parse_settings({
            "tokenizer": config["tokenizer"],
            "ranking": config["ranking"],
            "stemming": config["stemming"].lower() == "true",
            "remove_stopwords": (
                config["remove_stopwords"].lower() == "true"
            ),
            "k": data.get("k", 10)
        })

        result = search_recipes(query, settings)
        result["experiment_id"] = config_id

        comparisons.append(result)

    return jsonify({
        "query": query,
        "comparisons": comparisons
    })


@app.get("/api/evaluation")
def evaluation():
    comparison = read_csv(
        ROOT / "results" / "comparison.csv"
    )

    queries = read_csv(
        ROOT / "evaluation" / "query_set_upload.csv"
    )

    per_query = {}

    for config in comparison:
        config_id = config["experiment_id"]

        per_query[config_id] = read_csv(
            ROOT / "results" / "per_query" / f"{config_id}.csv"
        )

    return jsonify({
        "summary": comparison,
        "queries": queries,
        "per_query": per_query
    })


@app.get("/api/evaluation/query/<query_id>")
def evaluation_query(query_id):
    queries = {
        row["query_id"]: row
        for row in read_csv(
            ROOT / "evaluation" / "query_set_upload.csv"
        )
    }

    if query_id not in queries:
        return jsonify({"error": "Unknown query."}), 404

    judgments = {
        row["recipe_id"]: int(row["relevance"])
        for row in read_csv(
            ROOT / "evaluation" / "qrels.csv"
        )
        if row["query_id"] == query_id
    }

    comparisons = []

    for config in read_csv(
        ROOT / "experiments" / "configurations.csv"
    ):
        config_id = config["experiment_id"]

        settings = parse_settings({
            "tokenizer": config["tokenizer"],
            "ranking": config["ranking"],
            "stemming": config["stemming"].lower() == "true",
            "remove_stopwords": (
                config["remove_stopwords"].lower() == "true"
            ),
            "k": 10
        })

        result = search_recipes(
            queries[query_id]["query"],
            settings
        )

        result["experiment_id"] = config_id

        for recipe in result["results"]:
            recipe["relevance"] = judgments.get(
                recipe["recipe_id"]
            )

        comparisons.append(result)

    return jsonify({
        "query": queries[query_id],
        "judgments": judgments,
        "comparisons": comparisons
    })


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=int(os.environ.get("PORT", 5050)),
        debug=False
    )
