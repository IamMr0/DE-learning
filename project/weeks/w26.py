"""Reconcile retry-safe reverse ETL to a mock CRM destination."""

from pathlib import Path
from tempfile import mkdtemp

from project import serving
from project.io import DATES, database, query
from project.weeks._governance_capstone import load_sales
from project.workload import check, expect_failure


def destination(work):
    with database(work / "retail.db", read_only=True) as db:
        return query(db, "SELECT external_id, segment FROM crm_segment ORDER BY external_id")


def commit_without_acknowledgment(work):
    serving.sync_segment(work)
    raise RuntimeError("simulated acknowledgment loss after destination commit")


def run(work: Path) -> dict:
    work = Path(mkdtemp(prefix="sync-", dir=work))
    load_sales(work, DATES[:1])
    first = serving.sync_segment(work)
    check("initial membership", [row["external_id"] for row in first], ["C1"])
    load_sales(work, DATES[-1:])
    expect_failure("simulated failure before destination commit", serving.sync_segment, work, fail=True)
    after_rollback = destination(work)
    check("transaction retained prior segment", after_rollback, first)

    expect_failure("simulated acknowledgment loss after destination commit", commit_without_acknowledgment, work)
    committed = destination(work)
    check("lost acknowledgment still committed new membership",
          [row["external_id"] for row in committed], ["C1", "C2"])
    retried = serving.sync_segment(work)
    check("retry reconciles with destination", retried, committed)
    return {
        "title": "Reverse ETL delivery and reconciliation",
        "summary": "A local CRM mock verifies rollback before commit and retry after simulated acknowledgment loss.",
        "columns": ["Phase", "Destination members"],
        "rows": [
            ["Initial sync", len(first)],
            ["Failure before commit", len(after_rollback)],
            ["Lost acknowledgment after commit", len(committed)],
            ["Retried sync", len(retried)],
        ],
    }
