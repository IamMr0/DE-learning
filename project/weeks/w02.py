"""Profile click events, preserve rejects, and replay a corrected input."""

from collections import Counter
from pathlib import Path

from project.events import profile_events
from project.io import FIXTURES, atomic_write, csv_rows, json_lines, json_text


def reconcile(raw, profile):
    accounted = len(profile["events"]) + len(profile["duplicate_lines"]) + len(profile["rejected"])
    if raw != accounted:
        raise RuntimeError(f"event reconciliation failed: {raw} raw vs {accounted} classified")


def run(work: Path) -> dict:
    source = FIXTURES / "events.jsonl"
    lines = source.read_text(encoding="utf-8").splitlines()
    baseline = profile_events(source)
    reconcile(len(lines), baseline)
    atomic_write(work / "accepted.jsonl", json_lines(baseline["events"]))
    atomic_write(work / "rejects.jsonl", json_lines(baseline["rejected"]))

    rejected_line = baseline["rejected"][0]["line"]
    repair = dict(baseline["events"][0], event_id="e7")
    lines[rejected_line - 1] = json_text(repair)
    corrected = work / "corrected.jsonl"
    atomic_write(corrected, "\n".join(lines) + "\n")
    replay = profile_events(corrected)
    reconcile(len(lines), replay)
    if replay["rejected"] or len(replay["events"]) != len(baseline["events"]) + 1:
        raise RuntimeError("replay failed to recover the rejected event")
    atomic_write(work / "accepted-replay.jsonl", json_lines(replay["events"]))

    before = Counter(row["product_id"] for row in baseline["events"])
    after = Counter(row["product_id"] for row in replay["events"])
    rows = [[product["name"], before[product["product_id"]], after[product["product_id"]]]
            for product in csv_rows(FIXTURES / "products.csv")]
    return {
        "title": "Classify and recover retail clicks",
        "summary": f"Replay a copied fixture after repairing simulated malformed line {rejected_line}.",
        "columns": ["Metric", "Baseline", "Repaired replay"],
        "rows": [["Raw lines", len(lines), len(lines)],
                 ["Accepted", len(baseline["events"]), len(replay["events"])],
                 ["Duplicates", len(baseline["duplicate_lines"]), len(replay["duplicate_lines"])],
                 ["Rejected", len(baseline["rejected"]), len(replay["rejected"])], *rows],
    }
