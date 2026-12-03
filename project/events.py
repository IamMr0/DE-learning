"""Validation shared by Python, Spark staging, streaming, and governance labs."""

import json
from collections import Counter

from project.io import parse_utc


def parse_event(line, required=None):
    required = required or ("event_id", "event_time", "ingested_at", "event_type", "product_id", "customer_id")
    event = json.loads(line)
    if not isinstance(event, dict):
        raise ValueError("event must be a JSON object")
    for key in required:
        if not isinstance(event.get(key), str) or not event[key]:
            raise ValueError(f"missing or invalid {key}")
    if parse_utc(event["ingested_at"]) < parse_utc(event["event_time"]):
        raise ValueError("ingestion time precedes event time")
    if event["event_type"] != "view":
        raise ValueError("unsupported event type")
    return event


def profile_events(path):
    accepted = []
    duplicates = []
    rejected = []
    seen = set()
    with path.open(encoding="utf-8") as source:
        for line_number, line in enumerate(source, start=1):
            try:
                event = parse_event(line)
            except ValueError as error:
                rejected.append({"line": line_number, "reason": str(error)})
                continue
            if event["event_id"] in seen:
                duplicates.append(line_number)
                continue
            seen.add(event["event_id"])
            accepted.append(event)
    return {
        "counts": dict(Counter(event["event_type"] for event in accepted)),
        "events": accepted,
        "duplicate_lines": duplicates,
        "rejected": rejected,
    }
