# Evaluation and Experimental Results

Aayush Guragain
The Search Party

## Slide 1: Evaluation Methodology

- Fixed corpus of 10,000 recipes.
- 30 queries organized into 15 pairs.
- Six experimental configurations.
- Top 10 results retrieved per query.
- 1,800 retrieval entries and 613 unique judged pairs.
- Binary relevance judgments.
- Initial judgments generated using a language model.
- 54 flagged cases manually resolved by Ross.
- Complete relevance judgment coverage verified.

Evaluation metrics:
- Precision at 10
- Normalized Discounted Cumulative Gain at 10
- Mean Reciprocal Rank at 10

## Slide 2: Experimental Results

| Configuration | P@10 | nDCG@10 | MRR@10 |
|---|---:|---:|---:|
| E01: TF-IDF | 0.3067 | 0.4527 | 0.5234 |
| E02: Whitespace | 0.3100 | 0.4400 | 0.5049 |
| E03: Stemming | 0.3067 | 0.4269 | 0.5250 |
| E04: Stopword removal | 0.3033 | 0.4489 | 0.5234 |
| E05: TF | 0.2833 | 0.3965 | 0.5389 |
| E06: BM25 | 0.3667 | 0.5321 | 0.5739 |

Visuals:
- results/plots/p_10.png
- results/plots/ndcg_10.png
- results/plots/mrr_10.png

Key findings:
- BM25 achieved the highest score across all three metrics.
- Precision improved by 19.57% relative to TF-IDF.
- BM25 retrieved 110 relevant entries compared with 92.
- Stemming reduced vocabulary size by 24.8%.
- Preprocessing changes did not consistently improve retrieval.

## Slide 3: Analysis and Limitations

BM25 versus TF-IDF:
- 9 precision wins.
- 16 ties.
- 5 losses.

Base versus modified queries:
- BM25 base query precision: 57.33%.
- BM25 modified query precision: 16.00%.
- All six configurations performed worse on modified queries.
- Seven modified queries returned no relevant results
  across any configuration.

Example:
- Buttermilk pancakes: precision improved from 40% to 90%.
- Chicken soup without dairy: no relevant results.

Limitations:
- Lexical matching does not explicitly enforce exclusions.
- Relevance judgments cover pooled results only.
- Initial model judgments may contain errors.
- Statistical significance was not tested.

Conclusion:
The observed results support our hypothesis that BM25
retrieves more relevant recipes than TF-IDF at cutoff 10.
