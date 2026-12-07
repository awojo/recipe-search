# Experimental Results and Analysis

## Aggregate Results

The six experimental configurations were evaluated using
30 queries against a fixed corpus of 10,000 recipes.
Each configuration retrieved 10 recipes per query,
producing 300 retrieval entries per configuration and
1,800 entries across all six configurations.

The combined retrieval pool contained 613 unique
query-recipe pairs. Of these, 151 were judged relevant
and 462 were judged irrelevant. Every retrieved pair
had a corresponding binary relevance judgment.

| Configuration | P@10 | nDCG@10 | MRR@10 |
|---|---:|---:|---:|
| E01: TF-IDF baseline | 0.3067 | 0.4527 | 0.5234 |
| E02: Whitespace tokenizer | 0.3100 | 0.4400 | 0.5049 |
| E03: Stemming | 0.3067 | 0.4269 | 0.5250 |
| E04: Stopword removal | 0.3033 | 0.4489 | 0.5234 |
| E05: TF ranking | 0.2833 | 0.3965 | 0.5389 |
| E06: BM25 ranking | 0.3667 | 0.5321 | 0.5739 |

## Ranking Method Comparison

BM25 achieved the highest average score across all
three evaluation metrics. Compared with the TF-IDF
baseline, BM25 improved P@10 by 19.57%, nDCG@10 by
17.53%, and MRR@10 by 9.64%.

BM25 retrieved 110 relevant entries out of 300,
compared with 92 for TF-IDF and 85 for TF.

These results support our hypothesis that BM25 would
retrieve more relevant recipes in the top 10, on
average, than the TF-IDF baseline. Statistical
significance was not tested.

TF produced the lowest precision and nDCG scores.
However, its MRR exceeded that of the TF-IDF baseline.
This indicates that TF sometimes placed a relevant
recipe early in the ranking despite retrieving fewer
relevant recipes overall.

## Tokenization and Preprocessing

Whitespace tokenization produced a vocabulary of
31,726 terms, compared with 12,902 terms for regex
tokenization. Precision increased slightly from
0.3067 to 0.3100, while nDCG and MRR decreased.

Stemming reduced the vocabulary to 9,706 terms,
a reduction of approximately 24.8%. Precision remained
unchanged, while nDCG decreased from 0.4527 to 0.4269.
MRR increased slightly.

Stopword removal reduced the vocabulary to 12,749
terms. Precision and nDCG decreased slightly, while
MRR remained unchanged.

These results suggest that the preprocessing changes
tested here did not consistently improve retrieval
performance over the baseline.

## Base and Modified Queries

The evaluation queries consisted of 15 pairs.
Each pair contained a base query and a modified query
with an additional requirement.

| Configuration | Base P@10 | Modified P@10 |
|---|---:|---:|
| E01 | 0.4733 | 0.1400 |
| E02 | 0.4867 | 0.1333 |
| E03 | 0.4533 | 0.1600 |
| E04 | 0.4733 | 0.1333 |
| E05 | 0.4600 | 0.1067 |
| E06 | 0.5733 | 0.1600 |

All six configurations performed worse on modified
queries across all three evaluation metrics.

For BM25, precision decreased from 0.5733 on base
queries to 0.1600 on modified queries.

BM25 and stemming achieved the joint highest
precision on modified queries. However, neither
retrieved more than 1.6 relevant recipes per query
on average for this group.

## Individual Query Analysis

Compared with the TF-IDF baseline, BM25 improved
precision on nine queries, tied on sixteen queries,
and performed worse on five queries.

| Query | TF-IDF P@10 | BM25 P@10 |
|---|---:|---:|
| Buttermilk pancakes | 0.40 | 0.90 |
| Lentil soup | 0.40 | 0.90 |
| Baked macaroni and cheese | 0.50 | 0.80 |
| Macaroni and cheese | 0.50 | 0.80 |
| Chicken soup | 0.00 | 0.30 |
| Cucumber salad with vinegar dressing | 0.50 | 0.30 |
| Cheesecake | 0.80 | 0.60 |
| No-bake cheesecake | 0.50 | 0.30 |

BM25 returned at least one relevant recipe for
23 of the 30 queries, compared with 21 for the
TF-IDF baseline.

The following seven queries returned no relevant
recipes across any configuration:

- Chicken soup without dairy
- Buttermilk pancakes without eggs
- Slow cooker lamb stew
- Spaghetti meat sauce with ground pork
- Roasted tomato salsa
- Oatmeal peanut butter cookies
- Quinoa stuffed bell peppers

All seven were modified queries. The results show
that additional ingredient, preparation, and exclusion
requirements remain difficult for the retrieval system.

## Limitations

The retrieval methods primarily depend on lexical
matching. They do not explicitly enforce ingredient
exclusions or cooking requirements expressed in
natural language.

The relevance judgments cover the pooled top 10
results rather than every recipe in the corpus.
Therefore, a query with no relevant retrieved results
does not establish that no relevant recipe exists
in the corpus.

Initial relevance judgments were generated using a
language model. Ross Toth manually resolved 54 flagged
cases using the written relevance criteria and recipe
evidence. The remaining judgments were not independently
verified by a human assessor.

The evaluation used 30 queries and a sample of
10,000 recipes. The findings should be interpreted
within this experimental setup rather than generalized
to all recipe searches.

## Graphs and Reproducibility

The aggregate results are stored in
results/comparison.csv.

Individual query results are stored in
results/per_query/.

Detailed analysis is stored in
results/detailed_analysis.txt.

The experimental graphs are:

- results/plots/p_10.png
- results/plots/ndcg_10.png
- results/plots/mrr_10.png

All 18 aggregate metric values were independently
recalculated from the individual query results.
All verification checks passed.
