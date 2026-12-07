"""Run the pooled relevance judge on selected queries."""

import argparse
import csv
from pathlib import Path
from tempfile import TemporaryDirectory

from src.judge_relevance import EXPERIMENT_IDS, REPO_ROOT
from src.judge_relevance import main as run_judge


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query-ids", nargs="+", default=["Q5", "Q6"])
    parser.add_argument("--rankings-dir", type=Path, default=REPO_ROOT / "results" / "rankings")
    parser.add_argument("--queries", default=REPO_ROOT / "evaluation" / "query_set_upload.csv")
    parser.add_argument("--recipes", default=REPO_ROOT / "data" / "recipes_sample.csv")
    parser.add_argument("--judgments", default=REPO_ROOT / "evaluation" / "judgments_trial.csv")
    args = parser.parse_args(argv)

    with TemporaryDirectory() as directory:
        trial_dir = Path(directory)
        for experiment_id in EXPERIMENT_IDS:
            filename = f"{experiment_id}.csv"
            with (
                (args.rankings_dir / filename).open(encoding="utf-8-sig", newline="") as source,
                (trial_dir / filename).open("w", encoding="utf-8", newline="") as target,
            ):
                reader = csv.DictReader(source)
                writer = csv.DictWriter(target, fieldnames=reader.fieldnames)
                writer.writeheader()
                writer.writerows(row for row in reader if row["query_id"] in args.query_ids)

        run_judge([
            "judge",
            "--rankings-dir", str(trial_dir),
            "--queries", str(args.queries),
            "--recipes", str(args.recipes),
            "--judgments", str(args.judgments),
        ])


if __name__ == "__main__":
    main()
