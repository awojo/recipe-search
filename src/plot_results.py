import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--k", type=int, default=10)
    args = parser.parse_args()

    with open(args.input, encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    if not rows:
        raise ValueError("No experimental results found")

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    labels = [row["experiment_id"] for row in rows]

    metrics = {
        f"P@{args.k}": "Precision",
        f"NDCG@{args.k}": "NDCG",
        f"MRR@{args.k}": "Mean Reciprocal Rank",
    }

    for metric, title in metrics.items():
        values = [float(row[metric]) for row in rows]

        fig, ax = plt.subplots(figsize=(8, 5))

        bars = ax.bar(labels, values)

        ax.set_title(f"{title} at {args.k}")
        ax.set_xlabel("Experiment")
        ax.set_ylabel(metric)
        ax.set_ylim(0, 1.1)

        ax.bar_label(bars, fmt="%.4f", padding=3)

        fig.tight_layout()

        filename = metric.lower().replace("@", "_") + ".png"

        fig.savefig(output_dir / filename, dpi=300)
        plt.close(fig)

        print(f"Saved: {output_dir / filename}")


if __name__ == "__main__":
    main()
