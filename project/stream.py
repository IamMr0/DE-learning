"""Durable replay and event-time windows over a single ordered lab stream."""

from collections import Counter
from datetime import datetime, timezone

from project.events import parse_event
from project.io import FIXTURES, database, query, sha256_hex

WINDOW = 600
LATENESS = 300
STREAM_SCHEMA = """
CREATE TABLE IF NOT EXISTS stream_clock (
    stream TEXT PRIMARY KEY, max_time INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS stream_input (
    stream TEXT NOT NULL, source_partition INTEGER NOT NULL, source_offset INTEGER NOT NULL,
    decision TEXT NOT NULL, event_id TEXT, event_time INTEGER, product_id TEXT,
    PRIMARY KEY (stream, source_partition, source_offset)
);
CREATE UNIQUE INDEX IF NOT EXISTS stream_accepted_id
    ON stream_input(stream, event_id) WHERE decision = 'accepted';
CREATE TABLE IF NOT EXISTS stream_windows (
    stream TEXT NOT NULL, bucket INTEGER NOT NULL, product_id TEXT NOT NULL, views INTEGER NOT NULL,
    PRIMARY KEY (stream, bucket, product_id)
);
"""


def prepare(work):
    with database(work / "retail.db") as connection:
        connection.executescript(STREAM_SCHEMA)


def persist(work, stream, partition, offset, payload, fail=False):
    with database(work / "retail.db") as connection:
        connection.execute("BEGIN IMMEDIATE")
        prior = connection.execute(
            "SELECT decision FROM stream_input WHERE stream=? AND source_partition=? AND source_offset=?",
            (stream, partition, offset),
        ).fetchone()
        if prior:
            return "replayed"
        event_id = event_time = product_id = None
        try:
            event = parse_event(payload)
            event_id = event["event_id"]
            event_time = int(datetime.fromisoformat(event["event_time"]).timestamp())
            product_id = event["product_id"]
        except (UnicodeError, ValueError):
            decision = "invalid"
        else:
            clock = connection.execute("SELECT max_time FROM stream_clock WHERE stream=?", (stream,)).fetchone()
            seen = connection.execute(
                "SELECT 1 FROM stream_input WHERE stream=? AND event_id=? AND decision='accepted'",
                (stream, event_id),
            ).fetchone()
            if seen:
                decision = "duplicate"
            elif clock and event_time < clock["max_time"] - LATENESS:
                decision = "late"
            else:
                decision = "accepted"
                bucket = event_time // WINDOW * WINDOW
                connection.execute("""
                    INSERT INTO stream_windows VALUES (?, ?, ?, 1)
                    ON CONFLICT(stream, bucket, product_id) DO UPDATE SET views = views + 1
                """, (stream, bucket, product_id))
                connection.execute("""
                    INSERT INTO stream_clock VALUES (?, ?)
                    ON CONFLICT(stream) DO UPDATE SET max_time = MAX(max_time, excluded.max_time)
                """, (stream, event_time))
        connection.execute(
            "INSERT INTO stream_input VALUES (?, ?, ?, ?, ?, ?, ?)",
            (stream, partition, offset, decision, event_id, event_time, product_id),
        )
        if fail:
            raise RuntimeError("simulated stream failure before sink commit")
        return decision


def summary(work, stream):
    with database(work / "retail.db") as connection:
        connection.execute("BEGIN")
        counts = query(connection, """
            SELECT decision, COUNT(*) AS rows FROM stream_input WHERE stream=? GROUP BY decision
        """, (stream,))
        windows = query(connection, """
            SELECT bucket, product_id, views, bucket + ? <= max_time - ? AS finalized
            FROM stream_windows JOIN stream_clock USING (stream) WHERE stream=? ORDER BY bucket, product_id
        """, (WINDOW, LATENESS, stream))
        reference = query(connection, """
            SELECT event_time - ((event_time % ? + ?) % ?) AS bucket, product_id, COUNT(*) AS views
            FROM stream_input WHERE stream=? AND decision='accepted'
            GROUP BY 1, 2 ORDER BY 1, 2
        """, (WINDOW, WINDOW, WINDOW, stream))
    if reference != [{key: row[key] for key in ("bucket", "product_id", "views")} for row in windows]:
        raise RuntimeError("stream windows differ from batch reference")
    for row in windows:
        row["window_start"] = datetime.fromtimestamp(row.pop("bucket"), timezone.utc).isoformat()
        row["finalized"] = bool(row["finalized"])
    return {"counts": {row["decision"]: row["rows"] for row in counts}, "windows": windows}


def replay_file(work, path=FIXTURES / "events.jsonl", stop_after=None, fail_offset=None):
    prepare(work)
    payload = path.read_bytes()
    stream = "file-" + sha256_hex(payload)
    outcomes = Counter()
    for offset, line in enumerate(payload.splitlines()):
        if stop_after is not None and offset >= stop_after:
            break
        outcomes[persist(work, stream, 0, offset, line, fail=offset == fail_offset)] += 1
    return {"attempt": dict(outcomes), **summary(work, stream)}
