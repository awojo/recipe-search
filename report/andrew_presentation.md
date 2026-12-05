# Search Engine Presentation

## Slide 1: System Overview

- Random sample of 10,000 RecipeNLG recipes.
- Each recipe: title (counted three times),
  ingredients, and directions.
- Inverted index written in Python.

Visual: Search pipeline.

Query -> Normalize -> Tokenize -> Remove Stopwords
-> Stem -> Inverted Index -> Ranked Recipes

## Slide 2: Text Processing

- Whitespace tokenizer keeps punctuation: "onion,".
- Regex tokenizer keeps words only: "onion".
- Stopword removal: NLTK English list, 198 words.
- Porter stemming: "tomatoes" -> "tomato".

## Slide 3: Ranking Methods

- TF: log-scaled term frequency, cosine similarity.
- TF-IDF: adds inverse document frequency.
- BM25: term frequency saturation and recipe length
  normalization.

## Demo

- python -m src.search "spaghetti sauce"
- Repeat with --ranking tf and --ranking bm25.
