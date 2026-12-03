"""Compare a shuffle join with a broadcast join in local PySpark."""

import argparse
from collections import Counter

from pyspark.sql import SparkSession, functions as sql

from project.events import profile_events
from project.io import FIXTURES, csv_rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeat", type=int, default=1000)
    args = parser.parse_args()
    if args.repeat < 1:
        parser.error("--repeat must be positive")
    events = profile_events(FIXTURES / "events.jsonl")["events"]
    catalog = {row["product_id"]: row["category"] for row in csv_rows(FIXTURES / "products.csv")}
    base = [event["product_id"] for event in events] + ["P1"] * 10
    expected = {category: count * args.repeat for category, count in
                Counter(catalog[product] for product in base).items()}
    spark = (SparkSession.builder.master("local[2]").appName("retail-learning")
             .config("spark.sql.shuffle.partitions", "4")
             .config("spark.sql.autoBroadcastJoinThreshold", "-1")
             .config("spark.ui.enabled", "false").getOrCreate())
    try:
        products = spark.createDataFrame(list(catalog.items()), ["product_id", "category"])
        seed = spark.createDataFrame([(product,) for product in base], ["product_id"])
        event_rows = spark.range(args.repeat).crossJoin(seed).repartition(4, "product_id")
        for join_table in (products, sql.broadcast(products)):
            counts = event_rows.join(join_table, "product_id").groupBy("category").count()
            counts.explain()
            actual = {row.category: row["count"] for row in counts.collect()}
            print(actual)
            assert actual == expected
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
