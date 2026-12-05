import argparse
import csv
import hashlib
import random
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATASET_PATH = REPO_ROOT / "data" / "dataset" / "RecipeNLG_dataset.csv"
SAMPLE_PATH = REPO_ROOT / "data" / "recipes_sample.csv"

COLUMNS = ["recipe_id", "title", "ingredients", "directions", "link", "source", "NER"]


# The dataset is sorted by website, so its first rows all come from one site.
# Keep a uniform random sample of the whole file instead (reservoir sampling).
def reservoir_sample(rows, size, seed):
    rng = random.Random(seed)
    sample = []

    for count, row in enumerate(rows, start=1):
        if len(sample) < size:
            sample.append(row)
            continue

        # random() gives the same sequence on every Python version, so all
        # teammates get the same sample. randrange() does not promise that.
        position = int(rng.random() * count)
        if position < size:
            sample[position] = row

    return sample


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=DATASET_PATH)
    parser.add_argument("--output", type=Path, default=SAMPLE_PATH)
    parser.add_argument("--size", type=int, default=10_000)
    parser.add_argument("--seed", type=int, default=6821)
    args = parser.parse_args()

    print(f"Sampling {args.size:,} recipes from {args.input} ...", flush=True)

    with args.input.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        header = next(reader)

        # The first column is the dataset's own row index. It has no name in
        # the source file; we use it as the recipe ID everywhere.
        if header != [""] + COLUMNS[1:]:
            raise ValueError(f"Unexpected columns: {header}")

        sample = reservoir_sample(reader, args.size, args.seed)

    sample.sort(key=lambda row: int(row[0]))

    with args.output.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(COLUMNS)
        writer.writerows(sample)

    ids = ",".join(row[0] for row in sample)
    fingerprint = hashlib.sha256(ids.encode()).hexdigest()[:12]

    print(f"Saved {len(sample):,} recipes to {args.output}")
    print(f"Sample fingerprint: {fingerprint}")


if __name__ == "__main__":
    main()
