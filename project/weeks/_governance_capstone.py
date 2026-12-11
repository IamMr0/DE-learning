"""Shared fixture setup for the governance, serving, and capstone slices."""

from project import batch, ingest
from project.io import DATES, FIXTURES, atomic_write


def load_sales(work, dates=DATES):
    ingest.store_catalog(work)
    reports = []
    for day in dates:
        batch.extract(work, day)
        reports.append(batch.publish(work, day))
    return reports


def corrected_order_file(work):
    """Supply a valid price for the fixture line quarantined on the second day."""
    source = (FIXTURES / "order_lines.csv").read_text(encoding="utf-8")
    row = "O5,1,C2,P2,2025-01-02T14:00:00Z,completed,1,invalid"
    if row not in source.splitlines():
        raise RuntimeError("expected the fixture line awaiting a price correction")
    corrected = work / "corrected-orders.csv"
    atomic_write(corrected, source.replace(row, row.removesuffix("invalid") + "7.50"))
    return corrected
