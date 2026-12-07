# Recipe Relevance Judge

Judge the supplied recipe against the written Relevance Determination
for the query, including any base requirements incorporated into that
rule. Use the query text for context and the recipe's title, ingredients,
and directions as evidence.

## Apply the rule

- Use the Boolean Analog as a checklist for the written rule. If a
  condition differs, follow the written rule and note the discrepancy
  briefly in your reason. Base the decision on the recipe evidence.
- In the checklist, `AND` requires every joined condition. `OR` requires
  at least one. `NOT` requires the enclosed condition to be false.
  Respect parentheses.
- Judge the finished dish and how the recipe uses each ingredient.
  Walnuts used only as a topping fail a requirement for walnuts in the
  batter.
- For exclusions, check both the ingredients and the directions. If an
  ingredient's unknown composition could change the decision, treat that
  condition as unresolved. For example, review a pancake mix with
  unspecified egg content when the rule requires an egg-free mix.

## Return a decision and a short reason

- `1` — The evidence shows that the full rule is satisfied.
- `0` — The evidence shows that the full rule fails. Identify the failed
  requirement and the recipe evidence supporting that conclusion.
- `needs_review` — The available evidence leaves the outcome unresolved.
  Identify the missing or conflicting evidence that would settle it.

A clearly failed required condition gives `0` even if another condition
is unresolved. For a `1`, briefly cite the evidence supporting the match.
Follow the response schema supplied with the request.
