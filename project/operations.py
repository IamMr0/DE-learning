"""Freshness, governance, experiment quality, and local access examples."""

import hmac
import json
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

from project.events import parse_event
from project.io import FIXTURES, database, parse_utc, query

GOVERNANCE = Path(__file__).with_name("governance")


def health(work, logical_date, now, target_seconds=600):
    with database(work / "retail.db", read_only=True) as connection:
        connection.execute("BEGIN")
        outcomes = query(connection, """
            SELECT status, COUNT(*) AS runs, COALESCE(SUM(rejected), 0) AS rejected
            FROM batch_runs WHERE date=? GROUP BY status ORDER BY status
        """, (logical_date,))
        latest = connection.execute("""
            SELECT MAX(finished_at) FROM batch_runs WHERE date=? AND status='success'
        """, (logical_date,)).fetchone()[0]
    age_seconds = max(0, int((now - parse_utc(latest)).total_seconds())) if latest else None
    return {
        "date": logical_date, "last_success": latest, "age_seconds": age_seconds,
        "target_seconds": target_seconds, "stale": age_seconds is None or age_seconds > target_seconds,
        "outcomes": outcomes,
    }


def prometheus_text(report):
    outcomes = {row["status"]: row["runs"] for row in report["outcomes"]}
    age = report["age_seconds"] if report["age_seconds"] is not None else "+Inf"
    last_success = parse_utc(report["last_success"]).timestamp() if report["last_success"] else 0
    return (
        "# TYPE retail_batch_age_seconds gauge\n"
        f"retail_batch_age_seconds {age}\n"
        "# TYPE retail_batch_last_success_timestamp_seconds gauge\n"
        f"retail_batch_last_success_timestamp_seconds {last_success:.0f}\n"
        "# TYPE retail_batch_runs_total counter\n"
        f'retail_batch_runs_total{{status="success"}} {outcomes.get("success", 0)}\n'
        f'retail_batch_runs_total{{status="failed"}} {outcomes.get("failed", 0)}\n'
    )


def contract_report(path=FIXTURES / "events.jsonl"):
    contract = json.loads((GOVERNANCE / "events-contract.json").read_text(encoding="utf-8"))
    errors = []
    with path.open(encoding="utf-8") as source:
        seen = set()
        for line_number, line in enumerate(source, start=1):
            try:
                event = parse_event(line, contract["fields"])
                key = event["event_id"]
                if key in seen:
                    errors.append({"line": line_number, "reason": "duplicate event_id"})
                seen.add(key)
            except ValueError as error:
                errors.append({"line": line_number, "reason": str(error)})
    return {"dataset": contract["dataset"], "version": contract["version"], "violations": errors}


def restricted_view(work, requested_column="gross_sales_cents"):
    if requested_column not in {"date", "completed_orders", "gross_sales_cents"}:
        raise PermissionError("column is outside the teaching interface allowlist")
    with database(work / "retail.db", read_only=True) as connection:
        return query(connection, f"SELECT {requested_column} FROM daily_sales ORDER BY date")


def pseudonym(customer_id, secret):
    return hmac.new(secret, customer_id.encode("utf-8"), sha256).hexdigest()


def experiment_quality(rows):
    assignment = {}
    populations = Counter()
    duplicate = conflicting = 0
    for subject, variant in rows:
        if variant not in {"A", "B"}:
            raise ValueError("unknown variant")
        if subject in assignment:
            duplicate += 1
            conflicting += assignment[subject] != variant
        else:
            assignment[subject] = variant
            populations[variant] += 1
    return {"unique_by_variant": dict(populations), "duplicates": duplicate, "conflicts": conflicting}


def utc_now():
    return datetime.now(timezone.utc)
