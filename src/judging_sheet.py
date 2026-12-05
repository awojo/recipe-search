import argparse
import csv

from src.evaluation_loader import load_queries
from src.run_experiments import build_engine, load_configurations
from src.sample_dataset import REPO_ROOT, SAMPLE_PATH
from src.search_engine import load_recipes

COLUMNS = [
    "query_id",
    "query",
    "recipe_id",
    "title",
    "ingredients",
    "directions",
    "link",
    "relevance",
    "reason",
]


# Collect every recipe that any configuration ranks in its top k for a query.
# Each recipe is listed once per query and sorted by recipe ID, so the sheet
# does not show which configuration or rank returned it.
def pool_results(engines, queries, k):
    pool = []

    for query_id, query in queries.items():
        found = {}
        for engine in engines:
            for recipe, _ in engine.search(query, k):
                found[recipe["recipe_id"]] = recipe

        for recipe_id in sorted(found, key=int):
            pool.append((query_id, query, found[recipe_id]))

    return pool


# The byte order mark (utf-8-sig) lets Excel show characters such as "°".
def write_sheet(path, pool):
    with open(path, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(COLUMNS)

        for query_id, query, recipe in pool:
            writer.writerow(
                [
                    query_id,
                    query,
                    recipe["recipe_id"],
                    recipe["title"],
                    "\n".join(recipe["ingredients"]),
                    "\n".join(recipe["directions"]),
                    recipe["link"],
                    "",
                    "",
                ]
            )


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
        "--output", default=REPO_ROOT / "evaluation" / "judging_sheet.csv"
    )
    parser.add_argument("--k", type=int, default=10)
    args = parser.parse_args()

    queries = load_queries(args.queries)
    recipes = load_recipes(args.recipes)
    engines = [
        build_engine(recipes, config)
        for config in load_configurations(args.configurations)
    ]

    pool = pool_results(engines, queries, args.k)
    write_sheet(args.output, pool)

    print(f"Queries: {len(queries)}")
    print(f"Recipes to judge: {len(pool)}")
    print(f"Judging sheet saved to: {args.output}")


if __name__ == "__main__":
    main()
