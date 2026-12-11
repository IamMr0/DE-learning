"""Check a local file-to-HTTP handoff before publishing the setup report."""

import csv
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

from project.io import atomic_write


class QuietFileHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def run(work: Path) -> dict:
    source = work / "orders.csv"
    atomic_write(source, "order_id,status\nO1,completed\nO2,cancelled\nO3,completed\n")
    with source.open(encoding="utf-8", newline="") as stream:
        count = sum(1 for _ in csv.DictReader(stream))

    handler = partial(QuietFileHandler, directory=str(work))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        base = f"http://127.0.0.1:{server.server_port}"
        worker = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05})
        worker.start()
        try:
            with urlopen(f"{base}/orders.csv", timeout=3) as response:
                status = response.status
                if response.read() != source.read_bytes():
                    raise RuntimeError("HTTP response differs from the local CSV")
            try:
                urlopen(f"{base}/missing.csv", timeout=3).close()
            except HTTPError as error:
                missing = error.code
                error.close()
                if missing != 404:
                    raise
            else:
                raise RuntimeError("missing CSV unexpectedly resolved")
        finally:
            server.shutdown()
            worker.join()

    try:
        urlopen(f"{base}/orders.csv", timeout=3).close()
    except URLError as error:
        if not isinstance(error.reason, ConnectionRefusedError):
            raise
        stopped = "Connection refused"
    else:
        raise RuntimeError("fixture server still accepts requests")

    return {
        "title": "Trace a retail file over loopback",
        "summary": "Count CSV records and verify the response bytes, a missing path, and a closed listener.",
        "columns": ["Check", "Observed"],
        "rows": [["CSV data rows", count], ["Source request", status],
                 ["Missing path", missing], ["After shutdown", stopped]],
    }
