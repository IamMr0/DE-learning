"""Gate a versioned event feed and trace a reconciled sales metric."""

import json
from pathlib import Path

from project import batch, operations
from project.io import DATES, FIXTURES, atomic_write, json_text
from project.weeks._governance_capstone import load_sales
from project.workload import check


def validate_and_publish(candidate, published):
    report = operations.contract_report(candidate)
    if not report["violations"]:
        atomic_write(published, json_text(report) + "\n")
    return report


def run(work: Path) -> dict:
    raw = FIXTURES / "events.jsonl"
    initial = operations.contract_report(raw)
    rejected_lines = {item["line"] for item in initial["violations"]}
    atomic_write(work / "raw-quality.json", json_text(initial) + "\n")
    repaired = [json.loads(line) for number, line in enumerate(raw.read_text(encoding="utf-8").splitlines(), 1)
                if number not in rejected_lines]
    accepted = work / "clean.jsonl"
    published = work / "contract-status.json"
    atomic_write(accepted, "".join(json_text(row) + "\n" for row in repaired))
    clean = validate_and_publish(accepted, published)
    check("repaired feed violations", clean["violations"], [])

    prior = published.read_bytes()
    repaired[0]["product_id"] = 101
    breaking = work / "breaking.jsonl"
    atomic_write(breaking, "".join(json_text(row) + "\n" for row in repaired))
    broken = validate_and_publish(breaking, published)
    check("breaking change", broken["violations"], [{"line": 1, "reason": "missing or invalid product_id"}])
    check("prior quality publication retained", published.read_bytes(), prior)
    check("corrected candidate", validate_and_publish(accepted, published)["violations"], [])

    load_sales(work, DATES[-1:])
    verified = batch.reconcile(work, DATES[-1])
    lineage = json.loads((operations.GOVERNANCE / "lineage.json").read_text(encoding="utf-8"))
    return {
        "title": "Contract gate and sales lineage",
        "summary": "Quarantine duplicate and malformed click rows, reject a simulated breaking type change, and reconcile a separate sales metric.",
        "columns": ["Dataset", "Check", "Observed"],
        "rows": [
            *[[initial["dataset"], f"Raw line {item['line']}", item["reason"]] for item in initial["violations"]],
            [clean["dataset"], "Corrected feed rows", len(repaired)],
            [broken["dataset"], "Breaking candidate", broken["violations"][0]["reason"]],
            [clean["dataset"], "Published contract version", clean["version"]],
            [lineage["metric"], "Source fields", ", ".join(lineage["fields"][lineage["metric"]])],
            [lineage["metric"], verified["date"] + " reconciled cents", verified[lineage["metric"]]],
        ],
    }
