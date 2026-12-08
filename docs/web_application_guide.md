# Recipe Search Web Application

The Search Party
CS 6821 Information Retrieval
Western Michigan University, Fall 2026

## Overview

The web application provides a browser interface for the
existing recipe retrieval engine and experimental evaluation.

It uses Flask, HTML, CSS and JavaScript. It does not require
an external API, language model, paid service or API key
during normal application use.

## Installation

Clone the repository:

    git clone https://github.com/awojo/recipe-search.git
    cd recipe-search

Create a Python virtual environment:

    python3 -m venv .venv
    source .venv/bin/activate

Install dependencies:

    python -m pip install -r requirements.txt

## Dataset preparation

Obtain RecipeNLG from its authorized distribution source:

https://www.kaggle.com/datasets/paultimothymooney/recipenlg

Review and comply with the dataset license.

Extract RecipeNLG_dataset.csv into:

    data/dataset/RecipeNLG_dataset.csv

Generate the reproducible sample:

    python -m src.sample_dataset

The expected sample contains 10,000 recipes.

Expected dataset fingerprint: 52539e807936

The dataset is not included in the GitHub repository.

## Launching the application

From the repository root, regenerate the rankings if they are missing:

    python -m src.run_experiments --queries evaluation/query_set_upload.csv --output-dir results/rankings --k 10

Launch the application:

    python -m web.app

Open the following address in a browser:

    http://127.0.0.1:5050

Keep the terminal running while using the application.
Press Control+C to stop the server.

## Search page

Enter a recipe name, ingredients or other search terms.

Available settings include:

- Term frequency (TF)
- TF-IDF
- BM25
- Regex tokenization
- Whitespace tokenization
- Porter stemming
- Stopword removal
- Number of returned results

BM25 is the default because it achieved the highest
aggregate scores in our final experiments.

Changing search settings automatically refreshes the results.

Recipe cards display the rank, title, ingredient count,
retrieval score and matching ingredient lines when available.

View recipe opens the ingredients and directions.

Retrieval scores are ranking values, not relevance
percentages or probabilities. Raw scores from different
ranking methods are not directly comparable.

## Experiments page

Compare two or three configurations for the same query.

E01: TF-IDF baseline
E02: TF-IDF with whitespace tokenization
E03: TF-IDF with Porter stemming
E04: TF-IDF with stopword removal
E05: Term frequency (TF)
E06: BM25

The page displays ranked recipes alongside configuration
settings and measured search execution times.

## Evaluation page

The evaluation dashboard presents the final results
from 30 queries and six experimental configurations.

Available metrics:

- Precision@10
- nDCG@10
- MRR@10

The dashboard includes aggregate comparisons, base versus
modified query comparisons, individual query metrics
and ranked recipe relevance inspection.

The evaluation uses 613 unique pooled query-recipe pairs.
Initial relevance judgments were generated using a language
model. Ross manually resolved 54 flagged cases.

The final relevance labels are binary.

## Suggested demonstration

Search for buttermilk pancakes.

Compare E01 (TF-IDF baseline) and E06 (BM25).

Open Evaluation and select Q5, buttermilk pancakes.

Expected Precision@10:

- E01: 0.4000
- E06: 0.9000

This example shows how different ranking methods can
retrieve different numbers of relevant recipes.

## Testing

Run:

    python -m unittest discover -s evaluation -v

The application tests cover interface delivery, request
validation, retrieval, configuration comparison, evaluation
data and individual query relevance inspection.

Dataset-dependent tests require the prepared local sample.

## Limitations

The retrieval engine uses lexical matching.

Ingredient exclusions and dietary restrictions are not
explicitly enforced. Results should not be relied upon
for allergy or dietary safety decisions.

Evaluation judgments are pooled rather than exhaustive.

The original retrieval algorithms and experimental
results are unchanged by the web interface.

The Flask development server is intended for local use.
Local execution was selected for the recorded presentation.
Public deployment is not required.
