# Recipe Search Evaluation Guide

## Evaluation metrics

- Precision@10
- NDCG@10
- MRR@10

Relevance grades:
- 0: Not relevant
- 1: Partially relevant
- 2: Strongly relevant

Grades 1 and 2 count as relevant for Precision and MRR.
NDCG distinguishes between relevance grades.
Unjudged recipes are treated as nonrelevant.
NDCG is normalized using available relevance judgments.

## Required input files

### Queries

File: evaluation/queries.csv

Columns:
query_id,query

### Relevance judgments

File: evaluation/qrels.csv

Columns:
query_id,recipe_id,relevance

### Search engine rankings

Directory: results/rankings/

One CSV file per experimental configuration:
E01.csv, E02.csv, E03.csv, E04.csv, E05.csv, E06.csv

Columns:
query_id,recipe_id,rank,score

Recipe IDs must be consistent across all files.
Ranks start at 1 and must be consecutive.
Duplicate recipe IDs within a query are not allowed.

## Experimental methodology

Configurations are defined in experiments/configurations.csv.

E01 is the baseline.
E02 changes the tokenizer.
E03 enables stemming.
E04 enables stopword removal.
E05 changes the ranking method to TF.
E06 changes the ranking method to BM25.

Use the same corpus, queries, relevance judgments and
retrieval depth for every configuration.

Pool the top 10 results from all configurations for each
query and judge every unique recipe in that pool.
Keep judgments consistent across experiments.

## Installation

Run from the repository root:

python -m pip install -r requirements.txt

## Run tests

python -m unittest discover -s evaluation -v

## Compare experiments

python -m src.compare_experiments \
  --queries evaluation/queries.csv \
  --qrels evaluation/qrels.csv \
  --configurations experiments/configurations.csv \
  --rankings-dir results/rankings \
  --output results/comparison.csv \
  --k 10

## Generate graphs

python -m src.plot_results \
  --input results/comparison.csv \
  --output-dir results/plots

## Current limitations

Files in evaluation/fixtures contain synthetic test data.
They must not be reported as actual experimental results.

Evaluation requires the final search engine, corpus,
queries and manual relevance judgments.

Recall is not reported because complete corpus relevance
judgments are not currently available.

The CSV interface and experiment configurations are
proposed and require team confirmation.
