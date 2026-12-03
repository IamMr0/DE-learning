"""Compare an in-memory DataFrame with the line-by-line event parser."""

import pandas as pd

from project.events import profile_events
from project.io import FIXTURES


def main():
    profile = profile_events(FIXTURES / "events.jsonl")
    events = pd.DataFrame(profile["events"])
    events["event_time"] = pd.to_datetime(events["event_time"], utc=True)
    products = pd.read_csv(FIXTURES / "products.csv", usecols=["product_id", "category"])
    enriched = events.merge(products, on="product_id", how="left", validate="many_to_one", indicator=True)
    print(enriched.dtypes.to_string())
    print(enriched.isna().sum().to_string())
    print(enriched.groupby("category", dropna=False).size().to_string())
    assert enriched["event_type"].value_counts().to_dict() == profile["counts"]
    print("missing product lookups:", int((enriched["_merge"] == "left_only").sum()))


if __name__ == "__main__":
    main()
