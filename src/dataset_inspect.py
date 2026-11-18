import ast
import csv
from pathlib import Path

FEATURES = ("", "title", "ingredients", "directions", "link", "source", "NER")
LIST_FEATURES = {"ingredients", "directions", "NER"}


# Count missing values and empty or malformed lists in one recipe.
def check_completeness(recipe, counts):
    for feature in FEATURES:
        value = recipe.get(feature)
        totals = counts[feature]

        if value is None or value.strip() == "":
            totals["missing"] += 1
            continue

        if feature not in LIST_FEATURES:
            continue

        try:
            items = ast.literal_eval(value)
        except (ValueError, SyntaxError):
            totals["malformed_list"] += 1
            continue

        if not isinstance(items, list):
            totals["malformed_list"] += 1
            continue

        is_empty = True
        for item in items:
            if not isinstance(item, str) or item.strip() != "":
                is_empty = False
                break

        if is_empty:
            totals["empty_list"] += 1


# Match a recipe by its title, ingredients, and directions. Remember the first
# match and write each repeat with both line numbers and dataset IDs.
def check_duplicate(recipe, recipe_line, seen_recipes, writer):
    title = recipe.get("title")
    recipe_key = (title, recipe.get("ingredients"), recipe.get("directions"))
    recipe_index = recipe.get("")

    if recipe_key not in seen_recipes:
        seen_recipes[recipe_key] = (recipe_line, recipe_index)
        return False

    original_line, original_index = seen_recipes[recipe_key]
    writer.writerow([recipe_line, recipe_index, title, original_line, original_index])
    return True


# Read the dataset once and run both checks on every recipe. Track the starting
# line of each recipe because a single CSV record can span several lines.
def scan_dataset(input_path, duplicates_path):
    counts = {}
    for feature in FEATURES:
        counts[feature] = {"missing": 0, "empty_list": 0, "malformed_list": 0}

    seen_recipes = {}
    records_checked = 0
    duplicate_count = 0

    print("Starting inspection...", flush=True)
    with input_path.open(encoding="utf-8-sig", newline="") as input_file:
        reader = csv.reader(input_file)
        fieldnames = next(reader, [])
        for feature in FEATURES:
            if feature not in fieldnames:
                raise ValueError(f"Column {feature!r} not in dataset")

        with duplicates_path.open("w", encoding="utf-8", newline="") as duplicates_file:
            writer = csv.writer(duplicates_file)
            writer.writerow(
                [
                    "duplicate_line",
                    "duplicate_index",
                    "title",
                    "original_line",
                    "original_index",
                ]
            )

            next_line = reader.line_num + 1
            for row in reader:
                recipe_line = next_line
                next_line = reader.line_num + 1
                if not row:
                    continue

                recipe = dict(zip(fieldnames, row))
                records_checked += 1
                if records_checked % 10_000 == 0:
                    print(f"Recipes scanned: {records_checked:,}", flush=True)

                check_completeness(recipe, counts)
                if check_duplicate(recipe, recipe_line, seen_recipes, writer):
                    duplicate_count += 1

    return records_checked, counts, duplicate_count


# Write the completeness totals and missing percentage for each CSV column.
def write_completeness_report(output_path, records_checked, counts):
    with output_path.open("w", encoding="utf-8", newline="") as output_file:
        writer = csv.writer(output_file)
        writer.writerow(
            [
                "feature",
                "records_checked",
                "missing_count",
                "missing_percent",
                "empty_list_count",
                "malformed_list_count",
            ]
        )

        for feature in FEATURES:
            totals = counts[feature]
            missing_percent = 0
            if records_checked:
                missing_percent = totals["missing"] / records_checked * 100

            column_name = feature
            if feature == "":
                column_name = "Index"

            empty_lists = ""
            malformed_lists = ""
            if feature in LIST_FEATURES:
                empty_lists = totals["empty_list"]
                malformed_lists = totals["malformed_list"]

            writer.writerow(
                [
                    column_name,
                    records_checked,
                    totals["missing"],
                    round(missing_percent, 2),
                    empty_lists,
                    malformed_lists,
                ]
            )


# Locate the dataset, run the scan, and report where both CSVs were saved.
def main():

    script_dir = Path(__file__).resolve().parent  # src/
    repo_root = script_dir.parent
    data_dir = repo_root / "data"
    input_path = data_dir / "dataset" / "RecipeNLG_dataset.csv"

    results_dir = repo_root / "results"
    output_path = results_dir / "RecipeNLG_review.csv"
    duplicates_path = results_dir / "RecipeNLG_duplicates.csv"

    records_checked, counts, duplicate_count = scan_dataset(input_path, duplicates_path)
    write_completeness_report(output_path, records_checked, counts)

    print(f"Completeness report: {output_path}")
    print(f"Duplicate recipes found: {duplicate_count:,}")
    print(f"Duplicate report: {duplicates_path}")


if __name__ == "__main__":
    main()
