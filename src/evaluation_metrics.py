import math


def precision_at_k(ranked_ids, relevance, k=10):
    """Calculate the proportion of relevant results in the top k."""
    relevant = sum(
        relevance.get(doc_id, 0) > 0
        for doc_id in ranked_ids[:k]
    )
    return relevant / k


def dcg_at_k(grades, k=10):
    """Calculate discounted cumulative gain."""
    return sum(
        (2 ** grade - 1) / math.log2(rank + 2)
        for rank, grade in enumerate(grades[:k])
    )


def ndcg_at_k(ranked_ids, relevance, k=10):
    """Calculate normalized discounted cumulative gain."""
    actual = [
        relevance.get(doc_id, 0)
        for doc_id in ranked_ids[:k]
    ]
    ideal = sorted(relevance.values(), reverse=True)

    ideal_dcg = dcg_at_k(ideal, k)

    if ideal_dcg == 0:
        return 0.0

    return dcg_at_k(actual, k) / ideal_dcg


def reciprocal_rank(ranked_ids, relevance):
    """Return the reciprocal rank of the first relevant result."""
    for rank, doc_id in enumerate(ranked_ids, start=1):
        if relevance.get(doc_id, 0) > 0:
            return 1.0 / rank

    return 0.0


def mean_reciprocal_rank(rankings, judgments):
    """Calculate mean reciprocal rank across queries."""
    scores = [
        reciprocal_rank(ranking, judgments[query_id])
        for query_id, ranking in rankings.items()
    ]

    return sum(scores) / len(scores) if scores else 0.0
