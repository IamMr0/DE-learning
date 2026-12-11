"""Simulate Kafka group offsets over a retained fixture and real SQLite sink."""

from collections import Counter
from pathlib import Path

from project.io import FIXTURES, database
from project.stream import persist, prepare, summary


def run(work: Path) -> dict:
    topic = "retail-clicks-simulation"
    broker = work / "broker.db"
    raw_messages = (FIXTURES / "events.jsonl").read_bytes().splitlines()
    with database(broker) as conn:
        conn.executescript("""
            CREATE TABLE messages (offset INTEGER PRIMARY KEY, payload BLOB NOT NULL);
            CREATE TABLE groups (id TEXT PRIMARY KEY, next_offset INTEGER NOT NULL);
        """)
        conn.executemany("INSERT INTO messages VALUES (?, ?)", enumerate(raw_messages))
    prepare(work)

    def consume(group, crash_at=None):
        outcomes = Counter()
        with database(broker, read_only=True) as conn:
            committed = conn.execute("SELECT next_offset FROM groups WHERE id=?", (group,)).fetchone()
            start = committed["next_offset"] if committed else 0
            messages = list(conn.execute("SELECT * FROM messages WHERE offset>=? ORDER BY offset", (start,)))
        for message in messages:
            offset = message["offset"]
            outcomes[persist(work, topic, 0, offset, message["payload"])] += 1
            if offset == crash_at:
                return outcomes, offset
            with database(broker) as conn:
                conn.execute("""
                    INSERT INTO groups VALUES (?, ?)
                    ON CONFLICT(id) DO UPDATE SET next_offset=excluded.next_offset
                """, (group, offset + 1))
        return outcomes, start + len(messages)

    first, uncommitted = consume("retail", crash_at=3)
    resumed, next_offset = consume("retail")
    audit, audit_offset = consume("audit")
    durable = summary(work, topic)["counts"]
    with database(work / "retail.db", read_only=True) as conn:
        invalid_offsets = [row["source_offset"] for row in conn.execute(
            "SELECT source_offset FROM stream_input WHERE stream=? AND decision='invalid'", (topic,)
        )]
    if (sum(first.values()), uncommitted, resumed["replayed"], next_offset, audit["replayed"],
            audit_offset, durable, invalid_offsets) != (
        4, 3, 1, 8, 8, 8, {"accepted": 5, "duplicate": 1, "invalid": 1, "late": 1}, [5],
    ):
        raise RuntimeError("group offset recovery or durable sink check failed")
    return {
        "title": "Retained log and consumer recovery",
        "summary": "Single-partition Kafka simulation. The sink commits before the group offset, so restarting after a crash safely replays offset 3.",
        "columns": ["Probe", "Records read", "Replayed at sink", "Next group offset"],
        "rows": [
            ["First consumer, crash at offset 3", sum(first.values()), first["replayed"], uncommitted],
            ["First consumer, resume", sum(resumed.values()), resumed["replayed"], next_offset],
            ["Independent audit group", sum(audit.values()), audit["replayed"], audit_offset],
            ["Malformed record at offset 5", durable["invalid"], "—", "—"],
        ],
    }
