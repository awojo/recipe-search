import csv
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
METRICS = ["precision", "ndcg", "reciprocal_rank"]
CONFIGS = [f"E{i:02d}" for i in range(1, 7)]


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    queries = read_csv(
        ROOT / "evaluation/query_set_upload.csv"
    )

    scores = {}

    for config in CONFIGS:
        rows = read_csv(
            RESULTS / "per_query" / f"{config}.csv"
        )

        scores[config] = {
            row["query_id"]: {
                metric: float(row[metric])
                for metric in METRICS
            }
            for row in rows
        }

    lines = []

    def log(text=""):
        print(text)
        lines.append(text)

    log("DETAILED EXPERIMENTAL ANALYSIS")
    log("=" * 60)

    log("\n1. BM25 versus TF-IDF baseline")

    for metric in METRICS:
        baseline = mean(
            r[metric] for r in scores["E01"].values()
        )
        bm25 = mean(
            r[metric] for r in scores["E06"].values()
        )

        log(
            f"{metric}: {baseline:.4f} -> {bm25:.4f}"
            f" | absolute change: {bm25-baseline:+.4f}"
            f" | relative change: "
            f"{(bm25-baseline)/baseline*100:+.2f}%"
        )

    log("\n2. Base versus modified queries")

    for config in CONFIGS:
        log(f"\n{config}")

        for metric in METRICS:
            base = mean(
                scores[config][f"Q{i}"][metric]
                for i in range(1, 31, 2)
            )

            modified = mean(
                scores[config][f"Q{i}"][metric]
                for i in range(2, 31, 2)
            )

            log(
                f"  {metric}: base={base:.4f}, "
                f"modified={modified:.4f}, "
                f"change={modified-base:+.4f}"
            )

    log("\n3. BM25 precision wins, ties and losses")

    changes = []

    for q in queries:
        qid = q["query_id"]

        baseline = scores["E01"][qid]["precision"]
        bm25 = scores["E06"][qid]["precision"]
        difference = round(bm25 - baseline, 10)

        changes.append(
            (difference, qid, q["query"], baseline, bm25)
        )

    log(f"Wins: {sum(r[0] > 0 for r in changes)}")
    log(f"Ties: {sum(r[0] == 0 for r in changes)}")
    log(f"Losses: {sum(r[0] < 0 for r in changes)}")

    log("\n4. Largest BM25 improvements")

    for diff, qid, query, baseline, bm25 in sorted(
        changes, reverse=True
    )[:5]:
        log(
            f"{qid}: {query}: "
            f"{baseline:.2f} -> {bm25:.2f} ({diff:+.2f})"
        )

    log("\n5. Largest BM25 declines")

    for diff, qid, query, baseline, bm25 in sorted(
        changes
    )[:5]:
        log(
            f"{qid}: {query}: "
            f"{baseline:.2f} -> {bm25:.2f} ({diff:+.2f})"
        )

    log("\n6. Queries with zero relevant results across all configurations")

    for q in queries:
        qid = q["query_id"]

        if all(
            scores[c][qid]["precision"] == 0
            for c in CONFIGS
        ):
            log(f"{qid}: {q['query']}")

    log("\n7. Queries with at least one relevant result")

    for config in CONFIGS:
        count = sum(
            r["precision"] > 0
            for r in scores[config].values()
        )

        log(f"{config}: {count}/30 queries")

    log("\n8. Total relevant retrieval entries")

    for config in CONFIGS:
        count = round(
            sum(
                r["precision"] * 10
                for r in scores[config].values()
            )
        )

        log(f"{config}: {count}/300")

    output = RESULTS / "detailed_analysis.txt"
    output.write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )

    print(f"\nAnalysis saved to: {output}")


if __name__ == "__main__":
    main()
