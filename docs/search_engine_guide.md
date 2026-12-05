# Recipe Search Engine Guide

## Overview

The search engine indexes a random sample of 10,000
RecipeNLG recipes and returns the highest ranked
recipes for a query. It runs every configuration in
experiments/configurations.csv and writes rankings in
the format read by the evaluation programs.

## Installation

Run from the repository root:

python -m pip install -r requirements.txt

## Dataset

Download RecipeNLG (Kaggle Version 1):
https://www.kaggle.com/datasets/paultimothymooney/recipenlg

Place the CSV file at:
data/dataset/RecipeNLG_dataset.csv

Each person must agree to the RecipeNLG terms and
conditions. The dataset and the sample are not stored
in git.

## Create the sample

python -m src.sample_dataset

Output: data/recipes_sample.csv

The team sample prints:
Sample fingerprint: 52539e807936

A different fingerprint means a different sample.
Relevance judgments made on the team sample will not
apply to it.

## Search

python -m src.search "tomato garlic pasta"

Options:
--tokenizer regex or whitespace (default regex)
--stemming
--remove-stopwords
--ranking tf, tfidf or bm25 (default tfidf)
--k number of results (default 10)

Leave out the query for an interactive prompt.

## Generate experiment rankings

Requires evaluation/queries.csv with the columns
query_id,query

python -m src.run_experiments

Output: results/rankings/E01.csv to E06.csv

Columns:
query_id,recipe_id,rank,score

Recipe IDs are the row index of the original
RecipeNLG file. Use --k to change the number of
results per query. Compare the experiments using
docs/evaluation_guide.md.

## Create the judging sheet

Requires evaluation/queries.csv.

python -m src.judging_sheet

Output: evaluation/judging_sheet.csv

The sheet lists every recipe that any configuration
ranks in its top k for each query. A recipe returned
by several configurations is listed once. Recipes are
sorted by recipe ID, so the sheet does not show which
configuration or rank returned them.

Columns:
query_id,query,recipe_id,title,ingredients,directions,
link,relevance,reason

Fill in the relevance column for every row. The reason
column is optional. If the sheet is edited in Excel,
save it as CSV UTF-8. The judged sheet can be used as
evaluation/qrels.csv.

Use the same --k for the judging sheet, the experiment
rankings, and the evaluation programs.

## Run tests

python -m unittest discover -s evaluation -v

## Source files

- src/sample_dataset.py: draws the random sample.
- src/text_processing.py: normalization, tokenizers,
  stopword removal, and stemming.
- src/search_engine.py: inverted index and ranking.
- src/search.py: command-line search.
- src/run_experiments.py: writes the ranking files.
- src/judging_sheet.py: lists the recipes to judge.
- src/stopwords.txt: English list from the NLTK
  stopwords corpus, stored in the repository so that
  no NLTK data download is needed.

## Current limitations

Queries are matched word by word. A query such as
"pancakes without eggs" searches for eggs.

The regex tokenizer drops numbers, so "7-Up" and
"2% milk" lose those tokens.

The Matched line of the search output lists ingredient
lines only. Matches in the title or directions are not
shown there.
