"""Small Streamlit dashboard over the same serving queries as the HTML report."""

import argparse
from pathlib import Path

import streamlit as st

from project.serving import report_rows

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--work", type=Path, default=Path(".lab"))
args = parser.parse_args()

st.title("Retail sales")
category = st.selectbox("Category", ["All", "Electronics", "Stationery"])
rows = report_rows(args.work, category=None if category == "All" else category)
if rows:
    latest = rows[-1]["date"]
    st.caption(f"Latest UTC sales date in this view {latest}")
    st.table([
        {**row, "gross_sales_usd": f'{row["gross_sales_cents"] / 100:.2f}'}
        for row in rows
    ])
    st.bar_chart(rows, x="date", y="gross_sales_cents", x_label="UTC date", y_label="Gross sales (USD cents)")
else:
    st.info("No sales rows match this category.")
