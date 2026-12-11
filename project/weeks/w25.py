"""Serve reconciled gross sales at daily and product-category grains."""

from collections import defaultdict
from pathlib import Path

from project import batch, serving, warehouse
from project.io import DATES
from project.weeks._governance_capstone import load_sales
from project.workload import check


def run(work: Path) -> dict:
    load_sales(work)
    warehouse.build_warehouse(work)
    totals = serving.report_rows(work)
    categories = ("Electronics", "Stationery")
    sliced = [(category, row) for category in categories for row in serving.report_rows(work, category=category)]
    cents_by_date = defaultdict(int)
    for _, row in sliced:
        cents_by_date[row["date"]] += row["gross_sales_cents"]
    check("category amounts reconcile", dict(cents_by_date),
          {row["date"]: batch.reconcile(work, row["date"])["gross_sales_cents"] for row in totals})

    missing = serving.report_rows(work, date=DATES[-1], category="Unknown")
    check("unknown category returns an empty result", missing, [])
    recovered = serving.report_rows(work, date=DATES[-1], category="Stationery")
    check("supported category returns sales", [row["gross_sales_cents"] for row in recovered], [2000])
    serving.render_report(work)
    table = [[row["date"], "All", row["completed_orders"], row["gross_sales_cents"]] for row in totals]
    table.extend([row["date"], category, row["completed_orders"], row["gross_sales_cents"]]
                 for category, row in sliced)
    return {
        "title": "Gross sales by day and category",
        "summary": "Cents reconcile across categories. A single order can appear in several category counts. The unknown-category probe returned an empty result.",
        "columns": ["UTC date", "Category", "Completed orders", "Gross sales (cents)"],
        "rows": table,
    }
