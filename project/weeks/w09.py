"""Compare a full CSV scan with a manifest-pruned local JSON Lines scan."""

import csv
import json
from collections import Counter
from pathlib import Path

from project.events import profile_events
from project.io import DATES, FIXTURES, atomic_write, csv_rows, json_lines, json_text, sha256_hex

REPEATS = 1000


def scan_partition(work, manifest, day):
    partition = manifest[day]
    path = work / partition["path"]
    payload = path.read_bytes()
    if sha256_hex(payload) != partition["sha256"]:
        raise ValueError(f"checksum mismatch for {day}")
    rows = [json.loads(line) for line in payload.splitlines()]
    if len(rows) != partition["rows"]:
        raise ValueError(f"row count mismatch for {day}")
    return rows, len(payload)


def run(work: Path) -> dict:
    events = profile_events(FIXTURES / "events.jsonl")["events"]
    rows = [{"day": day, "id": f'{event["event_id"]}-{index}', "product": event["product_id"]}
            for day in DATES for index in range(REPEATS) for event in events]
    csv_path = work / "events.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, fieldnames=["day", "id", "product"])
        writer.writeheader()
        writer.writerows(rows)

    manifest = {}
    for day in DATES:
        partition = [row for row in rows if row["day"] == day]
        relative = f"day={day}/events.jsonl"
        payload = json_lines(partition)
        atomic_write(work / relative, payload)
        manifest[day] = {"path": relative, "rows": len(partition), "sha256": sha256_hex(payload.encode("utf-8"))}
    manifest_path = work / "manifest.json"
    atomic_write(manifest_path, json_text(manifest) + "\n")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    day = DATES[0]
    csv_input = csv_rows(csv_path)
    csv_counts = Counter(row["product"] for row in csv_input if row["day"] == day)
    pruned_input, pruned_bytes = scan_partition(work, manifest, day)
    pruned_counts = Counter(row["product"] for row in pruned_input)
    if csv_counts != pruned_counts:
        raise RuntimeError("partitioned result differs from the full scan")

    selected = work / manifest[day]["path"]
    good_payload = selected.read_text(encoding="utf-8")
    atomic_write(selected, "damaged partition\n")
    try:
        scan_partition(work, manifest, day)
    except ValueError as error:
        if str(error) != f"checksum mismatch for {day}":
            raise
    else:
        raise RuntimeError("the corrupt file passed the manifest check")
    atomic_write(selected, good_payload)
    if scan_partition(work, manifest, day) != (pruned_input, pruned_bytes):
        raise RuntimeError("the restored partition differs from the original")

    return {
        "title": "Prune retail events by date",
        "summary": "Local files simulate object keys. An injected checksum mismatch stops a selected partition scan and restoring the file recovers it.",
        "columns": ["Metric", "Unpartitioned CSV", "Partitioned JSON Lines"],
        "rows": [["Data files available", 1, len(manifest)], ["Data files opened", 1, 1],
                 ["Rows read", len(csv_input), len(pruned_input)],
                 ["Data bytes read", csv_path.stat().st_size, pruned_bytes],
                 *[[product, csv_counts[product], pruned_counts[product]] for product in sorted(csv_counts)]],
    }
