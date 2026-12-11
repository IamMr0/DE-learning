"""Replay an audited suppression request after a mock CRM restore."""

import json
from pathlib import Path
from tempfile import mkdtemp

from project import batch, serving
from project.io import DATES, atomic_write, database, json_text, query
from project.weeks._governance_capstone import load_sales
from project.workload import check


def copy_database(source, target):
    with database(source, read_only=True) as reader, database(target) as destination:
        reader.backup(destination)


def run(work: Path) -> dict:
    work = Path(mkdtemp(prefix="restore-", dir=work))
    live = work / "live"
    load_sales(live)
    before = serving.sync_segment(live)
    backup = work / "before-request.db"
    copy_database(live / "retail.db", backup)

    request = {"customer_id": "C1", "request_id": "fixture-delete-1"}
    ledger = work / "suppression-ledger.json"
    atomic_write(ledger, json_text(request) + "\n")
    first = serving.suppress_customer(live, **request)
    check("destination removal count", first["removed"], 1)
    check("duplicate request", serving.suppress_customer(live, **request), first)
    batch.publish(live, DATES[0])
    after_replay = serving.sync_segment(live)
    check("activation after batch replay", [row["external_id"] for row in after_replay], ["C2"])

    restored = work / "restored"
    copy_database(backup, restored / "retail.db")
    with database(restored / "retail.db", read_only=True) as db:
        before_ledger = query(db, "SELECT external_id FROM crm_segment ORDER BY external_id")
    check("backup restored old identities", len(before_ledger), len(before))
    serving.suppress_customer(restored, **json.loads(ledger.read_text(encoding="utf-8")))
    recovered = serving.sync_segment(restored)
    check("restored destination after external ledger replay", recovered, after_replay)
    return {
        "title": "Downstream suppression and backup restore",
        "summary": "A simulated CRM restore requires replaying the external suppression ledger before publishing destination counts.",
        "columns": ["Phase", "Rows"],
        "rows": [
            ["CRM before request", len(before)],
            ["Removed by the request", first["removed"]],
            ["CRM after batch replay", len(after_replay)],
            ["Restored CRM before ledger replay", len(before_ledger)],
            ["Restored CRM after ledger replay and sync", len(recovered)],
        ],
    }
