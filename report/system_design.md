# System Design

The recipe search engine was written in Python for
this project. It reads recipes, builds an inverted
index, and ranks recipes for a query. NLTK supplies
the Porter stemmer and the stopword list. All other
components were implemented for this project.

## Dataset and Sample

The system uses RecipeNLG (Bień et al., 2020), which
contains 2,231,142 recipes. The full file is sorted by
source website, so its first rows come from a single
site. A uniform random sample of 10,000 recipes is
drawn instead, using reservoir sampling with a fixed
seed. Every team member who runs the sampling program
on the same dataset file obtains the same sample.

Each recipe keeps the row index of the original file
as its recipe ID.

## Document Representation

Each recipe is indexed as one document containing its
title, ingredient lines, and directions.

The title is counted three times. It is usually the
only place that names the dish, but it is a single
line, while a recipe has about nine ingredient lines.

Directions are included because they are often the
only place that names the cooking method, such as
"slow cooker" or "grill".

## Text Processing

Recipes and queries pass through the same steps:
normalization, tokenization, optional stopword
removal, and optional stemming.

Normalization converts text to lowercase, replaces
curly apostrophes, and removes accents, so that
"Jalapeño" becomes "jalapeno".

Two tokenizers are compared:

| Tokenizer | "1/2 c. Onion, low-fat" |
|---|---|
| Whitespace | `1/2` `c.` `onion,` `low-fat` |
| Regex | `c` `onion` `low` `fat` |

The whitespace tokenizer splits on spaces only, so
punctuation stays attached to words. In the titles
and ingredients of 10,000 recipes, about 12% of
whitespace tokens had attached punctuation, such as
"onion," and "cheese,". The regex
tokenizer keeps runs of letters, with an optional
inner apostrophe ("baker's"). It removes punctuation
and quantities and splits hyphenated words.

Stopword removal uses the 198-word English list from
the NLTK stopwords corpus. Stopwords are removed
before stemming.

Stemming uses NLTK's Porter stemmer, so that
"tomatoes" and "tomato" become the same term.

## Inverted Index

For every term, the index stores the recipes that
contain it and the number of times it occurs in each.
It also stores each recipe's length and, for the
cosine ranking methods, the length of its weight
vector. A query is scored by reading only the entries
for its own terms.

## Ranking

Three ranking methods are supported: TF, TF-IDF, and
BM25. Their formulas are given in ranking_methods.md.

Recipes with equal scores are ordered by their
position in the sample, so every run produces the
same ranking.

## Design Choices

Three settings were chosen by comparing the top 10
results of each configuration on development queries
that are not part of the evaluation set:

- Counting the title three times improved queries
  that name a dish for all ranking methods. It lowered
  queries that list ingredients, most for TF-IDF.
- Indexing directions improved queries that name a
  cooking method for TF-IDF and BM25, and improved
  queries that list ingredients for all methods.
- Log-scaled term frequency gave better overall
  results than raw term counts for TF and TF-IDF.

The development queries were:

- Dishes: beef stew, chicken noodle soup, pumpkin pie,
  potato salad, lasagna, blueberry muffins, chocolate
  chip cookies, chili with beans, meatloaf, corn
  chowder.
- Ingredients: tomato garlic pasta, chicken rice
  garlic, potatoes onions cheese, ground beef beans
  onion, eggs milk flour sugar, shrimp lemon butter,
  carrots celery onion, zucchini tomatoes.
- Cooking methods: slow cooker pork, grilled chicken,
  baked salmon, stir fry beef, fried rice, roasted
  vegetables.

## Limitations

Queries are matched word by word. The system does not
understand negation, so "pancakes without eggs"
searches for eggs.

The regex tokenizer drops numbers, so product names
such as "7-Up" and "V8" lose their digits.

Only a 10,000-recipe sample is indexed.
