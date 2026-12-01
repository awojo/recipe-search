# Evaluation Methodology

The recipe search system is evaluated using Precision@10,
Normalized Discounted Cumulative Gain (NDCG@10), and
Mean Reciprocal Rank (MRR@10).

Each search query is evaluated using manually assigned
relevance judgments. Recipes are assigned one of three
relevance grades:

- 0: Not relevant
- 1: Partially relevant
- 2: Strongly relevant

For Precision and MRR, recipes with relevance grades
of 1 or 2 are considered relevant. NDCG uses all three
grades to account for different levels of relevance.

The proposed evaluation procedure pools the top 10
recipes retrieved by each experimental configuration.
Each unique recipe in the pool is judged for its
relevance to the corresponding query.

The same relevance judgments are used to evaluate
all experimental configurations.

The evaluation framework is implemented in Python.
It reads queries, relevance judgments, and ranked
search results from CSV files. It calculates individual
query scores and averages them across all queries.

Recall is excluded from the current evaluation because
the total number of relevant recipes in the corpus
is not known.

The evaluation framework was verified using 17 unit
tests and synthetic search results before integration
with the recipe search engine.
