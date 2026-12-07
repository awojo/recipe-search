"""Judge pooled recipe search results and export final relevance labels."""

import argparse
import csv
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory

from src.evaluation_loader import load_rankings

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
JUDGE_CONFIG_DIR = SCRIPT_DIR / "judge_config"
QUERY_COLUMNS = ("query_id", "query", "relevance_determination", "boolean_analog")
LEGACY_QUERY_HEADERS = {
    "Relevance Determination": "relevance_determination",
    "Boolean Analog": "boolean_analog",
}
QUERY_REFERENCE = re.compile(r"\bQ\d+\b")
BASE_RULE_PREFIX = re.compile(r"^The recipe meets (Q\d+)(?: and |, )")
EXPERIMENT_IDS = ("E01", "E02", "E03", "E04", "E05", "E06")
TOP_K = 10
QUERIES_PER_REQUEST = 2
JUDGMENT_COLUMNS = ("query_id", "recipe_id", "decision", "reason")
QREL_COLUMNS = ("query_id", "recipe_id", "relevance")


def load_query_rules(queries_path):
    """Return query text and both rubric fields, keyed by query ID."""
    query_rules = {}

    with open(queries_path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        # Accept earlier copies of upload1 with the original rubric headers.
        columns = [
            LEGACY_QUERY_HEADERS.get(column, column)
            for column in reader.fieldnames or []
        ]
        if len(columns) != len(set(columns)):
            raise ValueError("Duplicate query CSV columns")
        reader.fieldnames = columns
        missing_columns = set(QUERY_COLUMNS) - set(columns)
        if missing_columns:
            missing = ", ".join(sorted(missing_columns))
            raise ValueError(f"Missing query CSV columns: {missing}")

        for row in reader:
            for column in QUERY_COLUMNS:
                value = row.get(column)
                if value is None or not value.strip():
                    raise ValueError(f"Empty {column!r} on CSV line {reader.line_num}")

            query_id = row["query_id"]
            if query_id in query_rules:
                raise ValueError(f"Duplicate query ID: {query_id}")

            written_rule = row["relevance_determination"]
            boolean_analog = row["boolean_analog"]
            base_match = BASE_RULE_PREFIX.match(written_rule)

            # Earlier rows already have their own base references expanded.
            if base_match:
                base_id = base_match.group(1)
                if base_id not in query_rules:
                    raise ValueError(
                        f"{query_id}: base rule {base_id} must appear earlier"
                    )
                base_rule = query_rules[base_id]["relevance_determination"]
                added_requirements = written_rule[base_match.end() :]
                written_rule = f"{base_rule}\n\nThe recipe {added_requirements}"

            if QUERY_REFERENCE.search(written_rule):
                raise ValueError(
                    f"{query_id}: unresolved reference in Relevance Determination"
                )
            if QUERY_REFERENCE.search(boolean_analog):
                raise ValueError(f"{query_id}: Boolean Analog must be standalone")

            query_rules[query_id] = {
                "query": row["query"],
                "relevance_determination": written_rule,
                "boolean_analog": boolean_analog,
            }

    if not query_rules:
        raise ValueError("Query CSV contains no queries")

    return query_rules


def pool_rankings(rankings_dir):
    """Return a sorted list of unique (query_id, recipe_id) pairs."""
    rankings_dir = Path(rankings_dir)
    pooled_pairs = set()

    for experiment_id in EXPERIMENT_IDS:
        rankings_path = rankings_dir / f"{experiment_id}.csv"
        rankings_by_query = load_rankings(rankings_path)

        # The repo loader checks ranks and returns recipe IDs in rank order.
        for query_id, recipe_ids in rankings_by_query.items():
            for recipe_id in recipe_ids[:TOP_K]:
                pooled_pairs.add((query_id, recipe_id))

    # Sort by IDs so the judging order is independent of rank and experiment.
    return sorted(pooled_pairs)


def _read_judge_response(response):
    """Read the JSON from a completed, non-refusal API response."""
    if response.status != "completed":
        raise ValueError(f"Response status: {response.status}")
    if any(
        part.type == "refusal"
        for item in response.output
        if item.type == "message"
        for part in item.content
    ):
        raise ValueError("The model refused the request")
    return json.loads(response.output_text)


def judge_pair(
    query_rule,
    recipe,
    *,
    model="gpt-6.2-sol",
    instructions_path=JUDGE_CONFIG_DIR / "judge_instructions.md",
    output_schema_path=JUDGE_CONFIG_DIR / "pair_schema.json",
):
    """Send a live request for one pair and return its decision and reason."""
    from openai import OpenAI

    instructions = Path(instructions_path).read_text(encoding="utf-8")
    schema = json.loads(Path(output_schema_path).read_text(encoding="utf-8-sig"))
    # pair_schema.json defines the judgment object. The format wraps that
    # schema in the settings the Responses API uses to enforce it.
    output_format = {
        "type": "json_schema",
        "name": "recipe_relevance_judgment",
        "strict": True,
        "schema": schema,
    }
    judge_input = {
        "query": query_rule["query"],
        "relevance_determination": query_rule["relevance_determination"],
        "boolean_analog": query_rule["boolean_analog"],
        "recipe": {
            "title": recipe["title"],
            "ingredients": recipe["ingredients"],
            "directions": recipe["directions"],
        },
    }

    with OpenAI() as client:
        response = client.responses.create(
            model=model,
            instructions=instructions,
            input=json.dumps(judge_input, ensure_ascii=False),
            text={"format": output_format},
        )
        judgment = _read_judge_response(response)

    if not judgment["reason"].strip():
        raise ValueError("The judge returned a blank reason")
    return judgment


def _group_query_pools(pooled_pairs, query_rules, recipes_by_id):
    """Build one request group per query, in query-file order."""
    groups = {}
    seen_pairs = set()
    for query_id, recipe_id in pooled_pairs:
        pair = (query_id, recipe_id)
        if pair in seen_pairs:
            raise ValueError(f"Duplicate pooled pair: {pair}")
        seen_pairs.add(pair)

        # A query's rule is shared by all of its candidate recipes.
        if query_id not in groups:
            rule = query_rules[query_id]
            groups[query_id] = {
                "query_id": query_id,
                "query": rule["query"],
                "relevance_determination": rule["relevance_determination"],
                "boolean_analog": rule["boolean_analog"],
                "recipes": [],
            }

        # Send only the recipe evidence the judge needs.
        recipe = recipes_by_id[recipe_id]
        groups[query_id]["recipes"].append(
            {
                "recipe_id": recipe_id,
                "title": recipe["title"],
                "ingredients": recipe["ingredients"],
                "directions": recipe["directions"],
            }
        )
        if len(groups[query_id]["recipes"]) > len(EXPERIMENT_IDS) * TOP_K:
            raise ValueError(f"{query_id} exceeds the maximum pooled recipe count")

    return [groups[query_id] for query_id in query_rules if query_id in groups]


def _validate_batch_judgments(batch, judgments):
    """Check that the response contains exactly one usable judgment per pair."""
    # The schema controls the fields. Only the request tells us which IDs belong here.
    remaining_pairs = {
        (query["query_id"], recipe["recipe_id"])
        for query in batch
        for recipe in query["recipes"]
    }
    for judgment in judgments:
        pair = (judgment["query_id"], judgment["recipe_id"])
        if pair not in remaining_pairs:
            raise ValueError(f"Unexpected or duplicate judgment for {pair}")
        if judgment["decision"] not in ("0", "1", "needs_review"):
            raise ValueError(f"Invalid decision for {pair}")
        if not judgment["reason"].strip():
            raise ValueError(f"Blank reason for {pair}")
        remaining_pairs.remove(pair)

    if remaining_pairs:
        raise ValueError(f"Missing judgments for {sorted(remaining_pairs)}")


def judge_pool(
    pooled_pairs,
    query_rules,
    recipes_by_id,
    judgments_path,
    *,
    model="gpt-6.2-sol",
    instructions_path=JUDGE_CONFIG_DIR / "judge_instructions.md",
    output_schema_path=JUDGE_CONFIG_DIR / "judge_schema.json",
):
    """Call the live judge for two query pools at a time and save valid batches."""
    from openai import APIError, OpenAI

    query_groups = _group_query_pools(pooled_pairs, query_rules, recipes_by_id)
    if not query_groups:
        return 0

    instructions = Path(instructions_path).read_text(encoding="utf-8")
    # Apply the single-recipe rubric to each pair in the grouped request.
    instructions += (
        "\n\nReturn one judgment for every recipe under every supplied query. "
        "Copy its query_id and recipe_id exactly. If a recipe appears under "
        "two queries, judge it independently for each query."
    )
    output_format = json.loads(Path(output_schema_path).read_text(encoding="utf-8"))
    judgments_path = Path(judgments_path)
    judgments_path.parent.mkdir(parents=True, exist_ok=True)
    saved_count = 0

    # Exclusive creation protects earlier judgments, including manual edits.
    with OpenAI() as client, judgments_path.open("x", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=JUDGMENT_COLUMNS)
        writer.writeheader()

        for start in range(0, len(query_groups), QUERIES_PER_REQUEST):
            batch = query_groups[start : start + QUERIES_PER_REQUEST]
            query_ids = ", ".join(query["query_id"] for query in batch)

            try:
                response = client.responses.create(
                    model=model,
                    instructions=instructions,
                    input=json.dumps({"queries": batch}, ensure_ascii=False),
                    text={"format": output_format},
                )
                judgments = _read_judge_response(response)["judgments"]
                _validate_batch_judgments(batch, judgments)
            except (APIError, KeyError, TypeError, ValueError) as error:
                raise RuntimeError(f"Judging failed for {query_ids}: {error}") from error

            # Save only after the entire response has passed the coverage check.
            writer.writerows(judgments)
            file.flush()
            saved_count += len(judgments)
            print(f"{query_ids}: saved {len(judgments)} judgments ({saved_count} total)")

    return saved_count


def export_qrels(pooled_pairs, judgments_path, qrels_path):
    """Verify complete binary judgments and write the final qrels CSV."""
    judgments_path = Path(judgments_path)
    qrels_path = Path(qrels_path)
    if judgments_path.resolve() == qrels_path.resolve():
        raise ValueError("Choose a different path for qrels and the working judgments.")

    expected_pairs = set(pooled_pairs)
    if not expected_pairs:
        raise ValueError("The rankings contain no pooled pairs to export.")

    # Treat the saved decisions as final only after checking the entire CSV.
    decisions = {}
    with judgments_path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        required_columns = {"query_id", "recipe_id", "decision"}
        missing_columns = required_columns - set(reader.fieldnames or [])
        if missing_columns:
            missing = ", ".join(sorted(missing_columns))
            raise ValueError(f"Missing judgment CSV columns: {missing}")

        for row in reader:
            pair = (row["query_id"], row["recipe_id"])
            if pair not in expected_pairs:
                raise ValueError(f"Judgment is outside the current pool: {pair}")
            if pair in decisions:
                raise ValueError(f"Duplicate judgment: {pair}")
            decision = row["decision"]
            if decision == "needs_review":
                raise ValueError(f"Resolve the flagged judgment before export: {pair}")
            if decision not in ("0", "1"):
                raise ValueError(f"Expected a final 0 or 1 for {pair}, got {decision!r}")
            decisions[pair] = decision

    missing_pairs = expected_pairs - decisions.keys()
    if missing_pairs:
        examples = sorted(missing_pairs)[:5]
        raise ValueError(f"Missing {len(missing_pairs)} pooled judgments. Examples: {examples}")

    # Replace the final export only after the new CSV has been written in full.
    qrels_path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=qrels_path.parent) as temp_dir:
        temp_path = Path(temp_dir) / qrels_path.name
        with temp_path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(QREL_COLUMNS)
            for query_id, recipe_id in sorted(expected_pairs):
                writer.writerow([query_id, recipe_id, decisions[(query_id, recipe_id)]])
        temp_path.replace(qrels_path)

    return len(decisions)


def main(argv=None):
    """Read command-line arguments and run judging or export."""
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command")
    judge_command = commands.add_parser("judge", help="Send the pooled pairs to the live judge.")
    export_command = commands.add_parser("export", help="Export reviewed judgments to qrels.")

    for command in (judge_command, export_command):
        command.add_argument("--rankings-dir", type=Path, default=REPO_ROOT / "results" / "rankings")
        command.add_argument("--judgments", type=Path, default=REPO_ROOT / "evaluation" / "judgments.csv")

    judge_command.add_argument("--queries", type=Path, default=REPO_ROOT / "evaluation" / "queries.csv")
    judge_command.add_argument("--recipes", type=Path, default=REPO_ROOT / "data" / "recipes_sample.csv")
    export_command.add_argument("--qrels", type=Path, default=REPO_ROOT / "evaluation" / "qrels.csv")
    args = parser.parse_args(argv)

    # Showing help on a bare launch lets the user choose when to make live calls.
    if args.command is None:
        parser.print_help()
        return

    try:
        pooled_pairs = pool_rankings(args.rankings_dir)
        if args.command == "export":
            count = export_qrels(pooled_pairs, args.judgments, args.qrels)
            print(f"Exported {count} judgments to {args.qrels}")
            return

        from src.search_engine import load_recipes

        query_rules = load_query_rules(args.queries)
        recipes = load_recipes(args.recipes)
        recipes_by_id = {recipe["recipe_id"]: recipe for recipe in recipes}
        if len(recipes_by_id) != len(recipes):
            raise ValueError("The recipe sample contains duplicate recipe IDs.")

        count = judge_pool(pooled_pairs, query_rules, recipes_by_id, args.judgments)
        print(f"Saved {count} judgments to {args.judgments}")
    except (OSError, KeyError, ValueError, RuntimeError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
