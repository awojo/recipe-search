# Evaluation Metrics

## Precision@10

Precision measures the proportion of retrieved recipes
that are relevant to the query.

$$
P@k = \frac{\sum_{i=1}^{k} rel_i}{k}
$$

Here, rel_i is 1 if the recipe at rank i is relevant
and 0 otherwise. The cutoff k is set to 10.

## Normalized Discounted Cumulative Gain (NDCG@10)

NDCG measures ranking quality using graded relevance.
Relevant recipes appearing earlier receive more weight.

$$
DCG@k = \sum_{i=1}^{k}
\frac{2^{g_i}-1}{\log_2(i+1)}
$$

Here, g_i is the relevance grade at rank i.

$$
NDCG@k = \frac{DCG@k}{IDCG@k}
$$

IDCG is calculated by sorting the available relevance
judgments in descending order.

If IDCG is zero, NDCG is defined as zero.

## Mean Reciprocal Rank (MRR@10)

Reciprocal rank measures how early the first relevant
recipe appears in the ranked results.

$$
RR@10 = \frac{1}{r}
$$

Here, r is the rank of the first relevant recipe
within the top 10 results. If no relevant recipe
appears within the top 10, the score is zero.

$$
MRR@10 = \frac{1}{|Q|}
\sum_{q \in Q} RR@10(q)
$$

Here, Q represents the complete set of evaluation
queries.

All three metrics range from 0 to 1.
Higher values indicate better retrieval effectiveness.
