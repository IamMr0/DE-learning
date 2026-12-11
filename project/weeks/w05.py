"""Verify loopback HTTP retries and publish a snapshot with a compound cursor."""

import json
from datetime import datetime, timezone
from pathlib import Path
from threading import Thread
from urllib.error import HTTPError
from urllib.request import urlopen

from project.batch import extract, read_partition
from project.ingest import catalog_server, fetch_catalog, incremental_rows
from project.io import DATES, atomic_write, json_text


def request_fixture(failures, missing_second_page):
    statuses = []

    def track(url, timeout):
        if missing_second_page and url.endswith("?page=2"):
            url = url.replace("/products?", "/missing?")
        try:
            response = urlopen(url, timeout=timeout)
        except HTTPError as error:
            statuses.append(error.code)
            error.close()
            raise
        statuses.append(response.status)
        return response

    with catalog_server(fail_first=failures) as server:
        worker = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05})
        worker.start()
        try:
            products = fetch_catalog(f"http://127.0.0.1:{server.server_port}", delay=0, open_page=track)
        except HTTPError as error:
            if error.code != 404:
                raise
            products = None
        finally:
            server.shutdown()
            worker.join()
    return statuses, products


def refresh(work, failures=(), missing_second_page=False):
    statuses, products = request_fixture(failures, missing_second_page)
    if products is not None:
        # Freeze the time bound and resume after the first product in a tied timestamp.
        upper = datetime(2025, 1, 2, tzinfo=timezone.utc)
        first, cursor = incremental_rows(products[:1], upper=upper)
        rest, cursor = incremental_rows(products, cursor=cursor, upper=upper)
        if not first or len(first) + len(rest) != len(products):
            raise RuntimeError("compound cursor skipped a catalog row")
        atomic_write(work / "catalog-snapshot.json", json_text({
            "products": first + rest, "cursor": [cursor[0].isoformat(), cursor[1]],
        }) + "\n")
    return statuses


def run(work: Path) -> dict:
    snapshot = work / "catalog-snapshot.json"
    recovered = refresh(work, (503, 429))
    before = snapshot.read_bytes()
    failed = refresh(work, missing_second_page=True)
    if failed != [200, 404] or snapshot.read_bytes() != before:
        raise RuntimeError("terminal HTTP failure changed the snapshot")
    retry = refresh(work)
    if snapshot.read_bytes() != before:
        raise RuntimeError("successful retry changed the snapshot contents")
    catalog = json.loads(before)
    manifest = extract(work, DATES[0])
    count = len(read_partition(work, DATES[0]))

    return {
        "title": "Extract and checkpoint a paged catalog",
        "summary": "A loopback server injects simulated HTTP statuses. The catalog and cursor share one atomic snapshot.",
        "columns": ["Check", "Observed"],
        "rows": [["Initial HTTP statuses", ", ".join(map(str, recovered))],
                 ["Failed refresh statuses", ", ".join(map(str, failed))],
                 ["After terminal request", "Snapshot unchanged"],
                 ["Retry HTTP statuses", ", ".join(map(str, retry))],
                 ["Product IDs", ", ".join(row["product_id"] for row in catalog["products"])],
                 ["Cursor product ID", catalog["cursor"][1]], ["Raw orders partition rows", count],
                 ["Verified raw SHA-256", manifest["sha256"]]],
    }
