import csv
from pathlib import Path
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
OUTPUT = RESULTS / "plots"

OUTPUT.mkdir(parents=True, exist_ok=True)

configs = [f"E{i:02d}" for i in range(1, 7)]
scores = {}

for config in configs:
    path = RESULTS / "per_query" / f"{config}.csv"

    with path.open(newline="", encoding="utf-8-sig") as f:
        scores[config] = {
            row["query_id"]: float(row["precision"])
            for row in csv.DictReader(f)
        }


def save(fig, filename):
    fig.tight_layout()
    fig.savefig(
        OUTPUT / filename,
        dpi=300,
        bbox_inches="tight"
    )
    plt.close(fig)
    print(f"Saved: {OUTPUT / filename}")


# Graph 1: Base versus modified queries

base = [
    mean(scores[c][f"Q{i}"] for i in range(1, 31, 2))
    for c in configs
]

modified = [
    mean(scores[c][f"Q{i}"] for i in range(2, 31, 2))
    for c in configs
]

fig, ax = plt.subplots(figsize=(10, 5.5))

x = list(range(len(configs)))
width = 0.35

bars1 = ax.bar(
    [i - width / 2 for i in x],
    base,
    width,
    label="Base queries",
    color="#356A9A"
)

bars2 = ax.bar(
    [i + width / 2 for i in x],
    modified,
    width,
    label="Modified queries",
    color="#D89A45"
)

ax.bar_label(bars1, fmt="%.3f", padding=3)
ax.bar_label(bars2, fmt="%.3f", padding=3)

ax.set_xticks(x, configs)
ax.set_ylim(0, 0.7)
ax.set_ylabel("Precision at 10")
ax.set_xlabel("Experimental configuration")
ax.set_title("Base versus Modified Query Performance")
ax.legend()
ax.grid(axis="y", alpha=0.2)
ax.set_axisbelow(True)

save(fig, "base_vs_modified.png")


# Graph 2: Relevant retrieval entries

counts = [
    round(sum(scores[c].values()) * 10)
    for c in configs
]

fig, ax = plt.subplots(figsize=(9, 5))

colors = [
    "#7895B2" if c != "E06" else "#25856B"
    for c in configs
]

bars = ax.bar(configs, counts, color=colors)

ax.bar_label(bars, padding=4)
ax.set_ylim(0, 130)
ax.set_ylabel("Relevant retrieval entries")
ax.set_xlabel("Experimental configuration")
ax.set_title("Relevant Results out of 300 Retrieval Entries")
ax.grid(axis="y", alpha=0.2)
ax.set_axisbelow(True)

save(fig, "relevant_results.png")


# Graph 3: BM25 versus TF-IDF per query

query_ids = [f"Q{i}" for i in range(1, 31)]

differences = [
    round(scores["E06"][q] - scores["E01"][q], 10)
    for q in query_ids
]

colors = [
    "#25856B" if d > 0
    else "#C45B5B" if d < 0
    else "#A0A0A0"
    for d in differences
]

fig, ax = plt.subplots(figsize=(13, 5))

ax.bar(query_ids, differences, color=colors)
ax.axhline(0, color="black", linewidth=0.8)

ax.set_ylabel("Change in P@10")
ax.set_xlabel("Query ID")
ax.set_title("BM25 versus TF-IDF: Per Query Precision Change")
ax.tick_params(axis="x", rotation=45)
ax.set_ylim(-0.3, 0.6)
ax.grid(axis="y", alpha=0.2)
ax.set_axisbelow(True)

save(fig, "bm25_query_comparison.png")
