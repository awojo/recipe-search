# Evaluation and Reproduction Guide

Run all commands from the repository root with the
Python virtual environment activated.

The existing recipe sample must be available at
data/recipes_sample.csv.

## Input Files

- evaluation/query_set_upload.csv
- evaluation/qrels.csv
- experiments/configurations.csv
- data/recipes_sample.csv

The final query set contains 30 queries.
The relevance file contains 613 binary judgments.

## 1. Generate Rankings

    python -m src.run_experiments \
      --queries evaluation/query_set_upload.csv \
      --output-dir results/rankings \
      --k 10

## 2. Compare Configurations

    python -m src.compare_experiments \
      --queries evaluation/query_set_upload.csv \
      --qrels evaluation/qrels.csv \
      --configurations experiments/configurations.csv \
      --rankings-dir results/rankings \
      --output results/comparison.csv \
      --k 10

## 3. Generate Individual Query Results

    mkdir -p results/per_query

    for id in E01 E02 E03 E04 E05 E06; do
      python -m src.evaluate \
        --queries evaluation/query_set_upload.csv \
        --qrels evaluation/qrels.csv \
        --rankings "results/rankings/${id}.csv" \
        --output "results/per_query/${id}.csv" \
        --k 10
    done

## 4. Generate Graphs and Analysis

    python -m src.plot_results \
      --input results/comparison.csv \
      --output-dir results/plots \
      --k 10

    python -m src.analyze_results

    python -m src.plot_analysis

## 5. Run Unit Tests

    python -m unittest discover -s evaluation -v

## Evaluation Conventions

Relevance is binary:
- 0 means irrelevant.
- 1 means relevant.

Metrics are averaged across all 30 queries.

The ideal ranking for nDCG is based on the pooled
relevance judgments. Corpus-wide recall is not
reported because exhaustive judgments are unavailable.

All 1,800 retrieval entries in the final experiment
have corresponding relevance judgments.

## Cost and Reproducibility

The completed evaluation can be reproduced locally
without paid services or additional language model
API calls.

The original relevance judging process is documented
separately in docs/relevance_guide.md.
