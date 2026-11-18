# Export the first 20 recipes with all columns.
import csv
import itertools
from pathlib import Path


def main() -> None:

    data_dir = Path(__file__).resolve().parent.parent / "data"
    input_path = data_dir / "dataset" / "RecipeNLG_dataset.csv"
    output_path = data_dir / "20_row_scan.csv"

    with input_path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        # Read only 20 records
        recipes = list(itertools.islice(reader, 20))

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["index", "title", "ingredients", "directions", "link", "source", "NER"]
        )
        for recipe in recipes:
            writer.writerow(
                [
                    recipe[column]
                    for column in [
                        "",
                        "title",
                        "ingredients",
                        "directions",
                        "link",
                        "source",
                        "NER",
                    ]
                ]
            )


if __name__ == "__main__":
    main()
