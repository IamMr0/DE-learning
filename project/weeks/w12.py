"""Model cloud cost and restore a verified retail partition from a replica."""

import shutil
from decimal import Decimal
from pathlib import Path

from project import batch
from project.io import DATES


def run(work: Path) -> dict:
    day = DATES[1]
    writer = work / "primary"
    standby = work / "standby"
    manifest = batch.extract(writer, day)
    batch.publish(writer, day)
    expected = batch.reconcile(writer, day)
    shutil.copytree(writer / "raw", standby / "raw")

    try:
        batch.publish(writer, day, fail=True)
    except RuntimeError as error:
        if str(error) != "simulated failure before publish commit":
            raise
    else:
        raise RuntimeError("expected simulated worker loss")
    if batch.sales(writer) != [expected]:
        raise RuntimeError("worker loss modified the previous publication")

    (writer / "raw" / day / "manifest.json").unlink()
    try:
        batch.read_partition(writer, day)
    except FileNotFoundError:
        batch.publish(standby, day)
    else:
        raise RuntimeError("simulated primary zone loss was not detected")
    recovered = batch.reconcile(standby, day)
    if recovered != expected:
        raise RuntimeError("replica recovery changed the published total")

    usage = [
        ("Storage (GiB-month)", "50", "0.03"),
        ("Scan (TiB)", "1.5", "6"),
        ("Compute (hours)", "10", "0.2"),
        ("Egress (GiB)", "5", "0.1"),
    ]
    rows = []
    total = Decimal(0)
    for meter, quantity, rate in usage:
        charge = Decimal(quantity) * Decimal(rate)
        total += charge
        rows.append([meter, quantity, rate, f"{charge:.2f}"])
    rows.extend([
        ["Monthly total", "—", "—", f"{total:.2f}"],
        ["Worker loss", "Before commit", day, "Previous publication kept"],
        ["Replica recovery", f"{manifest['rows']} raw rows", day, f"{recovered['gross_sales_cents']} cents"],
    ])
    return {
        "title": "Cloud workload and replica recovery",
        "summary": "Illustrative monthly rates and a local zone-loss simulation. A standby rebuilds the checked partition from its replica.",
        "columns": ["Meter or check", "Usage", "Rate or partition", "Cost or result"],
        "rows": rows,
    }
