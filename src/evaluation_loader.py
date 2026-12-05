import csv


def load_queries(path):
    queries = {}

    with open(path, encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            query_id = row["query_id"]
            if query_id in queries:
                raise ValueError(f"Duplicate query: {query_id}")
            queries[query_id] = row["query"]

    return queries


def load_qrels(path):
    judgments = {}

    with open(path, encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            query_id = row["query_id"]
            recipe_id = row["recipe_id"]
            grade = int(row["relevance"])

            if grade not in (0, 1, 2):
                raise ValueError(f"Invalid relevance grade: {grade}")

            query_judgments = judgments.setdefault(query_id, {})

            if recipe_id in query_judgments:
                raise ValueError(f"Duplicate judgment: {query_id}, {recipe_id}")

            query_judgments[recipe_id] = grade

    return judgments


def load_rankings(path):
    results = {}

    with open(path, encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            query_id = row["query_id"]
            recipe_id = row["recipe_id"]
            rank = int(row["rank"])

            results.setdefault(query_id, []).append((rank, recipe_id))

    rankings = {}

    for query_id, entries in results.items():
        entries.sort()
        ranks = [rank for rank, _ in entries]
        ids = [recipe_id for _, recipe_id in entries]

        if ranks != list(range(1, len(entries) + 1)):
            raise ValueError(f"Invalid rank sequence: {query_id}")

        if len(ids) != len(set(ids)):
            raise ValueError(f"Duplicate recipe IDs: {query_id}")

        rankings[query_id] = ids

    return rankings
