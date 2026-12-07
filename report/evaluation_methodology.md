# Evaluation Methodology

## Dataset and Experimental Controls

All experiments used the same fixed sample of
10,000 recipes from RecipeNLG. The sample fingerprint
was verified as 52539e807936.

The corpus, query set, relevance judgments, and
retrieval cutoff were held constant across all six
experimental configurations.

## Query Design

Ross Toth designed 30 evaluation queries organized
into 15 pairs. Each pair contained a base recipe
query and a modified query that introduced an
additional requirement.

A written relevance rubric was prepared for every
query. These rubrics defined the conditions a recipe
needed to satisfy to be considered relevant.

## Experimental Configurations

E01 served as the baseline using regex tokenization,
no stemming, no stopword removal, and TF-IDF ranking.

Each remaining configuration changed one factor
relative to the baseline:

- E02: Whitespace tokenization
- E03: Stemming
- E04: Stopword removal
- E05: TF ranking
- E06: BM25 ranking

## Relevance Judgment Process

The top 10 results for each query were collected
from all six configurations. Duplicate query-recipe
pairs were removed from the combined pool.

This produced 613 unique pairs from 1,800 retrieval
entries. Each unique pair received one relevance
judgment shared across all configurations that
retrieved it.

Initial judgments were generated through the OpenAI
API using the model identified as gpt-6.2-sol in
the relevance judging documentation.

The model received the written relevance criteria,
recipe title, ingredients, and cooking directions.
References to base queries were expanded so that
the complete relevance criteria were available.

Ross Toth manually resolved 54 cases flagged for
review. Each flagged case was checked against the
written rubric and available recipe evidence.

The final judgments were binary:

- 1: Relevant
- 0: Irrelevant

The completed relevance judgment file contained
151 relevant and 462 irrelevant query-recipe pairs.

## Evaluation Metrics

Three metrics were used at a retrieval cutoff of 10:

- Precision at 10 (P@10)
- Normalized Discounted Cumulative Gain at 10 (nDCG@10)
- Mean Reciprocal Rank at 10 (MRR@10)

Metrics were calculated separately for each query
and averaged across the 30 evaluation queries.

The ideal ranking for nDCG was calculated using the
available pooled relevance judgments.

Recall was not reported because the complete set of
relevant recipes in the 10,000-recipe corpus was
not established.

## Research Hypothesis

The primary hypothesis was that BM25 would retrieve
more relevant recipes in the top 10, on average,
than the TF-IDF baseline.

Average P@10 was used as the primary measure for
evaluating this hypothesis. nDCG@10 and MRR@10 were
used to examine ranking quality and the position
of the first relevant result.

## Verification

All six configurations generated exactly 300
retrieval entries.

Validation confirmed:

- 30 unique evaluation queries
- 613 unique binary relevance judgments
- 1,800 total retrieval entries
- No duplicate query-recipe pairs within a ranking
- No missing relevance judgments
- No extra judgments outside the combined pool

All 18 aggregate metric values were independently
recalculated from the individual query results
and matched the recorded comparison results.

## Reproducibility

The existing relevance judgments can be reused to
reproduce the evaluation without making additional
language model API calls.

The ranking generation, evaluation, analysis, and
graph generation scripts run locally using Python.
