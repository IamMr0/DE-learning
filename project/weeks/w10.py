"""Demonstrate retail snapshot isolation with immutable local files and a manifest."""

import json
from pathlib import Path

from project import batch
from project.io import DATES, atomic_write, json_lines, json_text, sha256_hex


def stage_partition(work, rows):
    payload = json_lines(rows)
    key = sha256_hex(payload.encode("utf-8"))
    atomic_write(work / "objects" / f"{key}.jsonl", payload)
    return key


def commit(work, version, keys):
    manifest = {"version": version, "objects": keys}
    atomic_write(work / "snapshots" / f"{version}.json", json_text(manifest) + "\n")
    atomic_write(work / "current.json", json_text({"version": version}) + "\n")


def read_snapshot(work, version=None):
    latest = json.loads((work / "current.json").read_text(encoding="utf-8"))["version"]
    if version is None:
        version = latest
    if not 0 <= version <= latest:
        raise ValueError(f"snapshot version {version} is unpublished")
    manifest = json.loads((work / "snapshots" / f"{version}.json").read_text(encoding="utf-8"))
    rows = []
    for key in manifest["objects"]:
        payload = (work / "objects" / f"{key}.jsonl").read_bytes()
        if sha256_hex(payload) != key:
            raise ValueError(f"snapshot version {version} has a damaged object")
        rows.extend(json.loads(line) for line in payload.splitlines())
    return version, rows


def run(work: Path) -> dict:
    for day in DATES:
        batch.extract(work, day)
        batch.publish(work, day)
    partitions = batch.sales(work)

    first = stage_partition(work, partitions[:1])
    commit(work, 0, [first])
    initial = read_snapshot(work)
    second = stage_partition(work, partitions[1:])
    # Simulate a publisher stopping after upload and before changing the current version.
    stalled = read_snapshot(work)
    if stalled != initial:
        raise RuntimeError("staged objects changed the current snapshot")
    try:
        read_snapshot(work, 1)
    except ValueError as error:
        if str(error) != "snapshot version 1 is unpublished":
            raise
    else:
        raise RuntimeError("the uncommitted version was readable")

    retry = stage_partition(work, partitions[1:])
    if retry != second:
        raise RuntimeError("retry produced a different content address")
    commit(work, 1, [first, retry])
    current = read_snapshot(work)
    historical = read_snapshot(work, 0)
    if current != (1, partitions) or historical != initial:
        raise RuntimeError("publishing the new snapshot changed its predecessor")

    rows = []
    for label, (version, days) in (("Initial", initial), ("Interrupted", stalled),
                                   ("Retry", current), ("Historical read", historical)):
        rows.append([label, version, len(days), sum(day["gross_sales_cents"] for day in days)])
    return {
        "title": "Read versioned retail sales snapshots",
        "summary": "A single-writer manifest exercise simulates a versioned table. Uploading a file leaves the current snapshot intact until commit.",
        "columns": ["Read", "Version", "Published days", "Sales (cents)"],
        "rows": rows,
    }
