"""Simulate mapper attempts, shuffle partition load, and reducer publication."""

import json
from collections import Counter
from pathlib import Path
from zlib import crc32

from project.distributed import map_reduce
from project.io import atomic_write, json_text


def run(work: Path) -> dict:
    workers = 4
    balanced = ["P1", "P2", "P4", "P5"] * 3
    hot = ["P1"] * 9 + ["P2", "P4", "P5"]
    balanced_run = map_reduce(balanced, workers)
    # Files named by task ID are committed mapper outputs. Attempt files are scratch.
    for task in range(workers):
        keys = hot[task::workers]
        if task == 1:
            atomic_write(work / "task-1.attempt", json_text(Counter(keys[:1])))
            continue
        atomic_write(work / f"task-{task}.json", json_text(Counter(keys)))
    if len(list(work.glob("task-*.json"))) != workers - 1:
        raise RuntimeError("simulated mapper failure left an unexpected commit")
    atomic_write(work / "task-1.json", json_text(Counter(hot[1::workers])))
    partitions = [Counter() for _ in range(workers)]
    for task in range(workers):
        counts = json.loads((work / f"task-{task}.json").read_text(encoding="utf-8"))
        for key, count in counts.items():
            partitions[crc32(key.encode("utf-8")) % workers][key] += count
    retried = {"totals": dict(sum(partitions, Counter())),
               "records_per_partition": [part.total() for part in partitions]}
    if retried != map_reduce(hot, workers) or retried["totals"] != dict(Counter(hot)):
        raise RuntimeError("reducer result changed after mapper retry")
    atomic_write(work / "reducers.json", json_text(retried))
    return {
        "title": "MapReduce skew and task retry",
        "summary": "Local MapReduce simulation. The reducer reads four committed task files, ignores a partial attempt, and reconciles all 12 hot-key inputs.",
        "columns": ["Reducer partition", "Balanced input records", "Retried hot-key records"],
        "rows": [[index, baseline, recovered] for index, (baseline, recovered) in enumerate(
            zip(balanced_run["records_per_partition"], retried["records_per_partition"])
        )],
    }
