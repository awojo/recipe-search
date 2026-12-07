# Experimental Design

## Controlled Variables

- Corpus: 10,000 RecipeNLG recipes
- Sample fingerprint: 52539e807936
- Evaluation queries: 30
- Query pairs: 15
- Retrieval cutoff: 10
- Relevance scale: Binary (0 or 1)
- Unique relevance judgments: 613
- Evaluation metrics: P@10, nDCG@10, MRR@10

## Experimental Configurations

| ID | Tokenizer | Stemming | Stopword Removal | Ranking |
|---|---|---|---|---|
| E01 | Regex | No | No | TF-IDF |
| E02 | Whitespace | No | No | TF-IDF |
| E03 | Regex | Yes | No | TF-IDF |
| E04 | Regex | No | Yes | TF-IDF |
| E05 | Regex | No | No | TF |
| E06 | Regex | No | No | BM25 |

Each configuration changes one factor relative to
the E01 baseline.

## Research Hypothesis

BM25 will retrieve more relevant recipes in the
top 10, on average, than the TF-IDF baseline.

## Secondary Comparisons

- Regex versus whitespace tokenization
- Stemming versus no stemming
- Stopword removal versus no removal
- TF versus TF-IDF versus BM25
- Base queries versus modified queries
- Vocabulary size across preprocessing configurations

## Evaluation Procedure

1. Generate rankings using the fixed recipe sample.
2. Pool the top 10 results from all configurations.
3. Remove duplicate query-recipe pairs.
4. Assign binary relevance judgments using written rubrics.
5. Manually resolve cases flagged by the language model.
6. Verify complete relevance judgment coverage.
7. Calculate individual and aggregate evaluation metrics.
8. Compare results and generate visualizations.

The final evaluation uses the existing relevance
judgments and requires no additional API calls.
