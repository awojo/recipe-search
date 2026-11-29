import argparse
import csv
from pathlib import Path

from src.evaluation_loader import (
    load_queries,
    load_qrels,
    load_rankings,
)

from src.evaluation_metrics import (
    precision_at_k,
    ndcg_at_k,
    reciprocal_rank,
)


def evaluate(queries, judgments, rankings, k=10):
    if k <= 0:
        raise ValueError("k must be positive")

    if not queries:
        raise ValueError("No queries supplied")

    unknown = (set(judgments) | set(rankings)) - set(queries)

    if unknown:
        raise ValueError(f"Unknown query IDs: {unknown}")

    results = []

    for query_id in queries:
        if query_id not in judgments:
            raise ValueError(f"Missing judgments: {query_id}")

        relevance = judgments[query_id]
        ranked_ids = rankings.get(query_id, [])

        results.append({
            "query_id": query_id,
            "precision": precision_at_k(ranked_ids, relevance, k),
            "ndcg": ndcg_at_k(ranked_ids, relevance, k),
            "reciprocal_rank": reciprocal_rank(
                ranked_ids[:k], relevance
            ),
        })

    summary = {
        f"P@{k}": sum(r["precision"] for r in results) / len(results),
        f"NDCG@{k}": sum(r["ndcg"] for r in results) / len(results),
        f"MRR@{k}": sum(r["reciprocal_rank"] for r in results) / len(results),
    }

    return results, summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--queries", required=True)
    parser.add_argument("--qrels", required=True)
    parser.add_argument("--rankings", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--k", type=int, default=10)
    args = parser.parse_args()

    queries = load_queries(args.queries)
    judgments = load_qrels(args.qrels)
    rankings = load_rankings(args.rankings)

    results, summary = evaluate(
        queries, judgments, rankings, args.k
    )

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    with output.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    print(f"Queries evaluated: {len(results)}")

    for metric, value in summary.items():
        print(f"{metric}: {value:.4f}")

    print(f"Results saved to: {output}")


if __name__ == "__main__":
    main()
