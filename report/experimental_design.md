# Experimental Design

Six experimental configurations are proposed to
evaluate the effects of tokenization, stemming,
stopword removal, and ranking methods on recipe
retrieval effectiveness.

| Experiment | Tokenizer | Stemming | Stopword Removal | Ranking |
|---|---|---|---|---|
| E01 | Regex | No | No | TF-IDF |
| E02 | Whitespace | No | No | TF-IDF |
| E03 | Regex | Yes | No | TF-IDF |
| E04 | Regex | No | Yes | TF-IDF |
| E05 | Regex | No | No | TF |
| E06 | Regex | No | No | BM25 |

Experiment E01 serves as the baseline configuration.
Each subsequent experiment changes one variable
while keeping the remaining variables constant.

E02 evaluates the effect of whitespace tokenization
compared with regular expression tokenization.

E03 evaluates the effect of stemming on retrieval.

E04 evaluates the effect of removing stopwords.

E05 compares term frequency with term frequency
inverse document frequency ranking. Both use
log-scaled term frequency, 1 + ln(tf), so the
comparison isolates the IDF factor.

E06 compares Okapi BM25 (k1 = 1.2, b = 0.75) with
TF-IDF ranking.

All experiments will use the same recipe corpus,
search queries, relevance judgments, and retrieval
depth of 10.

Every configuration indexes the same fields: the
recipe title, counted three times, the ingredient
lines, and the directions. The title weight, the
inclusion of directions, and log-scaled rather than
raw term frequency were chosen on development
queries that are not part of the evaluation set.

The evaluation program generates a CSV comparison
table containing the average Precision@10, NDCG@10,
and MRR@10 for each configuration.

Matplotlib is used to generate graphs comparing
the performance of the six configurations.
