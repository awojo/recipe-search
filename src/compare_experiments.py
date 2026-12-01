import argparse
import csv
from pathlib import Path

from src.evaluate import evaluate
from src.evaluation_loader import (
    load_queries,
    load_qrels,
    load_rankings,
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--queries", required=True)
    parser.add_argument("--qrels", required=True)
    parser.add_argument("--configurations", required=True)
    parser.add_argument("--rankings-dir", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--k", type=int, default=10)
    args = parser.parse_args()

    queries = load_queries(args.queries)
    judgments = load_qrels(args.qrels)

    with open(args.configurations, encoding="utf-8") as file:
        configurations = list(csv.DictReader(file))

    if not configurations:
        raise ValueError("No experimental configurations")

    comparison = []

    for config in configurations:
        experiment_id = config["experiment_id"]

        rankings_path = (
            Path(args.rankings_dir) / f"{experiment_id}.csv"
        )

        if not rankings_path.exists():
            raise FileNotFoundError(rankings_path)

        rankings = load_rankings(rankings_path)

        _, summary = evaluate(
            queries, judgments, rankings, args.k
        )

        row = {**config, **summary}
        comparison.append(row)

        print(experiment_id, summary)

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    with output.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file, fieldnames=comparison[0].keys()
        )
        writer.writeheader()
        writer.writerows(comparison)

    print(f"Comparison saved to: {output}")


if __name__ == "__main__":
    main()
