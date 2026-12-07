# Query Design and Relevance Judging

## Slide 1 — What counts as a relevant recipe?

- Designed **30 evaluation queries in 15 pairs**. Each pair starts with a dish and adds one requirement.
- **Chicken soup** requires a finished soup containing chicken meat and broth or stock.
- **Chicken soup without dairy** applies the same rule and excludes dairy ingredients.

**Example.** Chicken soup made with cream is relevant to the base query and irrelevant to the dairy-free query. The paired queries distinguish a result that misses the dish from one that misses the added requirement.

## Slide 2 — How were results judged across configurations?

- Pooled the **top 10 results per query** from each of six ranking configurations.
- Judged each distinct query–recipe pair once and shared that judgment across every configuration that retrieved it.
- Expanded references to base queries so the model received the full relevance rule alongside the recipe title, ingredients, and directions.

## Slide 3 — How were the final judgments produced?

- Used a language model for initial judgments and verified that every requested pair received exactly one usable decision.
- Manually resolved **54 flagged cases** using the written rules and recipe evidence.
- Verified coverage and exported **613 binary relevance judgments** for scoring across all six configurations.
