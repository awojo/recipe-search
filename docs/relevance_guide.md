# Using judge_relevance.py for recipe relevance judgments

## Reproducing the completed evaluation

The final 613 binary judgments are available in `evaluation/qrels.csv`.

Reproducing the completed evaluation does not require new judgments,
an OpenAI API key or additional API calls.

The following instructions document the original live judging process.
Do not run the live judge to reproduce the final results.

Use `src/judge_relevance.py` to generate and export recipe relevance judgments. The `judge` command sends the pooled recipes to the OpenAI API and saves the model's decisions. The `export` command turns the reviewed decisions into the team's `qrels.csv`.

## 1. Check the setup

Open `recipe-search-main` in VS Code. Run the commands in this guide from the repo root with your `py314` environment active. The live judge uses the `openai` package and your `OPENAI_API_KEY` environment variable.

**Required files**

| Index | Repo-relative path | Purpose |
|---:|---|---|
| 1 | `src/judge_relevance.py` | Runs the judge and exports the final judgments. |
| 2 | `src/evaluation_loader.py` and `src/search_engine.py` | The team's existing ranking and recipe loaders. |
| 3 | `evaluation/query_set_upload.csv` | Final query set with `query_id`, `query`, `relevance_determination`, and `boolean_analog`. |
| 4 | `data/recipes_sample.csv` | The verified team recipe sample used to produce the rankings. |
| 5 | `results/rankings/E01.csv` through `E06.csv` | Ranked results for the same queries and sample. |
| 6 | `src/judge_config/judge_instructions.md` | Judge instructions. The written Relevance Determination governs each judgment. |
| 7 | `src/judge_config/judge_schema.json` | Structured Outputs configuration for pooled judging. |
| 8 | `src/judge_config/pair_schema.json` | Schema for the separate `judge_pair()` helper. |

Start with your existing ranking CSVs. Regenerate them only if a ranking file
is missing or the query text or recipe sample has changed since the rankings
were produced.

To see the available commands without making an API call, run the following or press **F5** with the existing **Debug judge_relevance** configuration.

```cmd
python -m src.judge_relevance --help
```

## 2. Generate pooled judgments

```cmd
python -m src.judge_relevance judge --queries evaluation/query_set_upload.csv
```

This makes live API calls using `gpt-6.2-sol`. The script takes the top 10 results per query from each configuration and keeps each distinct query–recipe pair once. It sends two complete query pools per request, or one for the final request if the number of queries is odd. It saves each validated response to `evaluation/judgments.csv`.

The working CSV contains `query_id`, `recipe_id`, `decision`, and `reason`. If a request fails, earlier saved batches remain in the CSV. Automatic resume is pending. Use a fresh filename for a new run and carry the same filename through review and export.

```cmd
python -m src.judge_relevance judge --queries evaluation/query_set_upload.csv --judgments evaluation/judgments_run2.csv
```

## 3. Review the working judgments

Open the working CSV and filter the `decision` column for `needs_review`. For each flagged pair, check the reason, the recipe evidence, and the written rule in `evaluation/query_set_upload.csv`. Enter a final `0` for irrelevant or `1` for relevant. Keep the query and recipe IDs intact. You can update the reason to document your decision.

## 4. Export the final judgments

For the default working file, run:

```cmd
python -m src.judge_relevance export
```

If you used a different working file, pass it explicitly:

```cmd
python -m src.judge_relevance export --judgments evaluation/judgments_run2.csv
```

Export rebuilds the pool from the rankings and checks that each pair has exactly one final binary decision. A successful export writes `evaluation/qrels.csv` with `query_id`, `recipe_id`, and `relevance`. The team's evaluator uses that file with the saved rankings.

## Check a single pair

To investigate an individual judgment, call `judge_pair(query_rule, recipe)` from Python with one loaded rubric and one recipe record. It makes a live API call and returns a decision and reason for that pair.
