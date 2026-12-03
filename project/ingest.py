"""Local HTTP pagination, retries, snapshots, and incremental cursors."""

import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from threading import Thread
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlsplit
from urllib.request import urlopen

from project.io import FIXTURES, atomic_write, csv_rows, json_text, parse_utc


def catalog_page(products, page):
    return {
        "items": [products[page - 1]],
        "next_page": page + 1 if page < len(products) else None,
    }


def catalog_server(port=0, fail_first=()):
    products = csv_rows(FIXTURES / "products.csv")
    failures = iter(fail_first)

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            target = urlsplit(self.path)
            if target.path != "/products":
                self.send_error(404)
                return
            status = next(failures, None)
            if status:
                self.send_error(status)
                return
            try:
                page = int(parse_qs(target.query).get("page", ["1"])[0])
            except ValueError:
                self.send_error(400)
                return
            if page < 1 or page > len(products):
                self.send_error(404)
                return
            payload = json_text(catalog_page(products, page)).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, *_args):
            # The client and manifests record the useful evidence.
            return

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def fetch_catalog(base_url, attempts=3, delay=0.05, open_page=urlopen):
    if attempts < 1:
        raise ValueError("attempts must be positive")
    items = []
    page = 1
    seen = set()
    while page is not None:
        if page in seen:
            raise ValueError("catalog returned a pagination cycle")
        seen.add(page)
        for attempt in range(attempts):
            try:
                with open_page(f"{base_url}/products?page={page}", timeout=3) as response:
                    payload = json.load(response)
                break
            except (URLError, TimeoutError) as error:
                if isinstance(error, HTTPError) and error.code not in {429, 500, 502, 503, 504}:
                    raise
                if attempt == attempts - 1:
                    raise
                time.sleep(delay * 2 ** attempt)
        items.extend(payload["items"])
        page = payload["next_page"]
    return items


def fixture_catalog(use_http=False):
    if not use_http:
        products = csv_rows(FIXTURES / "products.csv")
        failures = iter((503, 429))

        def open_fixture(url, timeout):
            status = next(failures, None)
            if status:
                raise HTTPError(url, status, "fixture response", None, None)
            page = int(parse_qs(urlsplit(url).query)["page"][0])
            return BytesIO(json_text(catalog_page(products, page)).encode("utf-8"))

        return fetch_catalog("http://fixture.invalid", delay=0, open_page=open_fixture)

    with catalog_server(fail_first=(503, 429)) as server:
        worker = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
        worker.start()
        try:
            return fetch_catalog(f"http://127.0.0.1:{server.server_port}")
        finally:
            server.shutdown()
            worker.join()


def store_catalog(work, use_http=False):
    products = fixture_catalog(use_http)
    atomic_write(work / "raw" / "products.json", json_text(products) + "\n")
    return products


def catalog_snapshot(work):
    path = work / "raw" / "products.json"
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return csv_rows(FIXTURES / "products.csv")


def incremental_rows(rows, cursor=None, upper=None):
    """Select a half-open window on a compound cursor over one stable snapshot."""
    def row_key(row):
        return parse_utc(row["updated_at"]), row["product_id"]

    selected = [
        row for row in rows
        if (cursor is None or row_key(row) > cursor)
        and (upper is None or row_key(row)[0] < upper)
    ]
    selected.sort(key=row_key)
    return selected, row_key(selected[-1]) if selected else cursor
