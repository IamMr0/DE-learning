"""Audit temporal training splits and a point-in-time SQL feature."""

import json
from pathlib import Path

from project import ml
from project.io import database
from project.workload import check


def point_in_time_probe(work):
    # Synthetic customer history with one delayed purchase and one future purchase.
    examples = [(12, 12), (16, 18), (18, 18)]
    with database(work / "feature-audit.db") as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS purchases (
                event_day INTEGER PRIMARY KEY, available_day INTEGER NOT NULL CHECK (available_day >= event_day)
            );
        """)
        db.executemany("INSERT OR REPLACE INTO purchases VALUES (?, ?)", examples)
        rows = list(db.execute("""
            WITH reference(as_of_day) AS (VALUES (17), (18))
            SELECT as_of_day,
                   COUNT(event_day) AS event_time_only,
                   SUM(CASE WHEN available_day <= as_of_day THEN 1 ELSE 0 END) AS available_at_prediction
            FROM reference LEFT JOIN purchases ON event_day BETWEEN as_of_day - 6 AND as_of_day
            GROUP BY as_of_day ORDER BY as_of_day
        """))
    return [list(row) for row in rows]


def run(work: Path) -> dict:
    artifact = ml.train(work)
    dataset = work / "ml" / "datasets" / f"{artifact['dataset_id']}.jsonl"
    examples = [json.loads(line) for line in dataset.read_text(encoding="utf-8").splitlines()]
    splits = ("train", "validation", "test")
    dates = {split: [item["as_of_day"] for item in examples if item["split"] == split] for split in splits}
    gaps = [min(dates[next_split]) - max(dates[split]) - artifact["horizon_days"]
            for split, next_split in zip(splits, splits[1:])]
    check("label horizons stay before the next split", min(gaps) > 0, True)
    probe = point_in_time_probe(work)
    check("point-in-time SQL counts", probe, [[17, 2, 1], [18, 3, 3]])
    metrics = artifact["metrics"]
    return {
        "title": "Point-in-time features and training splits",
        "summary": "The synthetic model uses temporal splits. The SQL audit shows what the delayed purchase would leak into a day-17 feature.",
        "columns": ["Dataset", "Metric", "Value"],
        "rows": [
            *[[split, "Examples", len(dates[split])] for split in splits],
            ["test", "Logistic Brier score", metrics["test"]["brier"]],
            ["test", "Constant baseline Brier score", artifact["constant_test_brier"]],
            *[[f"Day {day}", "Event time only", naive] for day, naive, _ in probe],
            *[[f"Day {day}", "Available at prediction", safe] for day, _, safe in probe],
        ],
    }
