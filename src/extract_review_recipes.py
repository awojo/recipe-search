"""Export recipe details for judgments flagged for review."""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JUDGMENTS = ROOT / "evaluation" / "judgments_full.csv"
QUERIES = ROOT / "evaluation" / "query_set_upload.csv"
SAMPLES = ROOT / "data" / "recipes_sample.csv"
OUTPUT = ROOT / "evaluation" / "judgments_needs_review.csv"
COLUMNS = ("recipe_id", "title", "ingredients", "directions")


def needs_review(value):
    return value.strip().casefold().replace("_", " ") == "needs review"


def main():
    with JUDGMENTS.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        header = next(reader)
        query_id_column = header.index("query_id")
        recipe_id_column = header.index("recipe_id")
        reason_column = header.index("reason")
        decision_column = header.index("decision") if "decision" in header else 3
        flagged = [
            (row[query_id_column], row[recipe_id_column], row[reason_column])
            for row in reader
            if needs_review(row[decision_column]) or needs_review(row[3])
        ]

    recipe_ids = {recipe_id for _, recipe_id, _ in flagged}
    with SAMPLES.open(encoding="utf-8-sig", newline="") as file:
        recipes = {
            row["recipe_id"]: {column: row[column] for column in COLUMNS}
            for row in csv.DictReader(file)
            if row["recipe_id"] in recipe_ids
        }

    with QUERIES.open(encoding="utf-8-sig", newline="") as file:
        determinations = {
            row["query_id"]: row["relevance_determination"]
            for row in csv.DictReader(file)
        }

    rows = [
        dict(
            recipes[recipe_id],
            query_id=query_id,
            reason=reason,
            relevance_determination=determinations[query_id],
        )
        for query_id, recipe_id, reason in flagged
    ]
    with OUTPUT.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file, fieldnames=("query_id", *COLUMNS, "reason", "relevance_determination")
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} review rows to {OUTPUT}")


if __name__ == "__main__":
    main()
