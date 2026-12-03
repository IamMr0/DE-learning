"""Shared fixture, time, and storage helpers."""

import csv
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile

FIXTURES = Path(__file__).with_name("fixtures")
DATES = ("2025-01-01", "2025-01-02")


def csv_rows(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def parse_utc(value):
    instant = datetime.fromisoformat(value)
    if instant.tzinfo is None:
        raise ValueError("timestamp requires a UTC offset")
    return instant.astimezone(timezone.utc)


def json_text(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False)


def json_lines(rows):
    return "".join(json_text(row) + "\n" for row in rows)


def sha256_hex(data):
    return sha256(data).hexdigest()


def atomic_write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as staged:
        staged.write(content.encode("utf-8"))
        temporary = Path(staged.name)
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


@contextmanager
def database(path, read_only=False):
    if read_only:
        connection = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True, timeout=30)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(path, timeout=30)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def query(connection, sql, parameters=()):
    return [dict(row) for row in connection.execute(sql, parameters)]
