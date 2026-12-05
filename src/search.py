import argparse
import sys

from src.sample_dataset import SAMPLE_PATH
from src.search_engine import RANKINGS, SearchEngine, load_recipes
from src.text_processing import TOKENIZERS, Analyzer


def show_results(engine, query, k):
    results = engine.search(query, k)

    if not results:
        print("No matching recipes.")
        return

    for rank, (recipe, score) in enumerate(results, start=1):
        matched = engine.matched_ingredients(query, recipe)

        print(f"\n{rank}. {recipe['title']}")
        print(f"   Matched: {'; '.join(matched) or '(title or directions only)'}")
        print(f"   {len(recipe['ingredients'])} ingredients | {recipe['link']}")
        print(f"   Score {score:.4f} | recipe ID {recipe['recipe_id']}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("query", nargs="?", help="omit for an interactive prompt")
    parser.add_argument("--recipes", default=SAMPLE_PATH)
    parser.add_argument("--tokenizer", choices=sorted(TOKENIZERS), default="regex")
    parser.add_argument("--stemming", action="store_true")
    parser.add_argument("--remove-stopwords", action="store_true")
    parser.add_argument("--ranking", choices=RANKINGS, default="tfidf")
    parser.add_argument("--k", type=int, default=10)
    args = parser.parse_args()

    # Recipe text may hold characters the Windows console cannot print.
    sys.stdout.reconfigure(errors="replace")

    analyzer = Analyzer(args.tokenizer, args.stemming, args.remove_stopwords)
    engine = SearchEngine(load_recipes(args.recipes), analyzer, args.ranking)
    print(f"Indexed {len(engine.recipes):,} recipes, {len(engine.postings):,} terms.")

    if args.query:
        show_results(engine, args.query, args.k)
        return

    while True:
        try:
            query = input("\nSearch (blank to quit): ").strip()
        except EOFError:
            break
        if not query:
            break
        show_results(engine, query, args.k)


if __name__ == "__main__":
    main()
