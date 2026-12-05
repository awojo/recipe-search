import argparse
import csv
from pathlib import Path

from src.evaluation_loader import load_queries
from src.sample_dataset import REPO_ROOT, SAMPLE_PATH
from src.search_engine import SearchEngine, load_recipes
from src.text_processing import Analyzer


def parse_flag(value):
    # Spreadsheet programs save booleans as TRUE/FALSE, so ignore case.
    flag = value.strip().lower()
    if flag not in ("true", "false"):
        raise ValueError(f"Expected true or false, got {value!r}")
    return flag == "true"


def build_engine(recipes, config):
    analyzer = Analyzer(
        tokenizer=config["tokenizer"],
        stemming=parse_flag(config["stemming"]),
        remove_stopwords=parse_flag(config["remove_stopwords"]),
    )
    return SearchEngine(recipes, analyzer, config["ranking"])


def load_configurations(path):
    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def write_rankings(path, engine, queries, k):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["query_id", "recipe_id", "rank", "score"])

        for query_id, query in queries.items():
            for rank, (recipe, score) in enumerate(engine.search(query, k), start=1):
                writer.writerow([query_id, recipe["recipe_id"], rank, f"{score:.6f}"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--recipes", default=SAMPLE_PATH)
    parser.add_argument(
        "--queries", default=REPO_ROOT / "evaluation" / "queries.csv"
    )
    parser.add_argument(
        "--configurations", default=REPO_ROOT / "experiments" / "configurations.csv"
    )
    parser.add_argument(
        "--output-dir", type=Path, default=REPO_ROOT / "results" / "rankings"
    )
    parser.add_argument("--k", type=int, default=10)
    args = parser.parse_args()

    queries = load_queries(args.queries)
    recipes = load_recipes(args.recipes)
    configurations = load_configurations(args.configurations)

    args.output_dir.mkdir(parents=True, exist_ok=True)

    for config in configurations:
        engine = build_engine(recipes, config)
        output = args.output_dir / f"{config['experiment_id']}.csv"
        write_rankings(output, engine, queries, args.k)
        print(f"{config['experiment_id']}: {len(engine.postings):,} terms -> {output}")


if __name__ == "__main__":
    main()
