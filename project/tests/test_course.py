"""Run the lab's correctness and failure-recovery checks with unittest."""

import json
import unittest
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from project.__main__ import capstone
from project import batch, distributed, foundations, ingest, ml, operations, serving, stream, warehouse
from project.events import profile_events
from project.io import DATES, FIXTURES, database, query

EXPECTED = [
    {"date": "2025-01-01", "completed_orders": 1, "gross_sales_cents": 3000},
    {"date": "2025-01-02", "completed_orders": 2, "gross_sales_cents": 3250},
]


class CourseTests(unittest.TestCase):
    def setUp(self):
        test_runs = Path(".lab/tests")
        test_runs.mkdir(parents=True, exist_ok=True)
        temporary = TemporaryDirectory(dir=test_runs)
        self.addCleanup(temporary.cleanup)
        self.work = Path(temporary.name)

    def publish_dates(self):
        for logical_date in DATES:
            batch.extract(self.work, logical_date)
            batch.publish(self.work, logical_date)

    def test_fixture_validation_and_contract(self):
        report = profile_events(FIXTURES / "events.jsonl")
        self.assertEqual(report["counts"], {"view": 6})
        self.assertEqual(report["duplicate_lines"], [4])
        self.assertEqual([item["line"] for item in report["rejected"]], [6])
        self.assertEqual([item["line"] for item in operations.contract_report()["violations"]], [4, 6])

    def test_pagination_and_compound_cursor(self):
        products = ingest.store_catalog(self.work)
        self.assertEqual([product["product_id"] for product in products], ["P1", "P2"])
        self.assertEqual(ingest.catalog_snapshot(self.work), products)
        first, cursor = ingest.incremental_rows(products[:1])
        second, _ = ingest.incremental_rows(products, cursor=cursor)
        self.assertEqual([part[0]["product_id"] for part in (first, second)], ["P1", "P2"])

    def test_sql_and_database_behavior(self):
        output = foundations.sql_report(self.work)
        self.assertEqual(output["daily_sales"], EXPECTED)
        self.assertEqual(output["preserve_customers_without_orders"][-1], {"customer_id": "C3", "orders": 0})
        self.assertEqual(output["seven_day_sum"][-1]["trailing_cents"], 6250)
        self.assertTrue(foundations.database_probe(self.work)["rolled_back"])

    def test_batch_rerun_and_failure_leave_published_data_intact(self):
        self.publish_dates()
        self.assertEqual(batch.sales(self.work), EXPECTED)
        rerun = batch.publish(self.work, DATES[0])
        self.assertEqual(rerun["duplicate"], 1)
        with self.assertLogs(level="ERROR"):
            with self.assertRaisesRegex(RuntimeError, "simulated failure"):
                batch.publish(self.work, DATES[1], fail=True)
        self.assertEqual(batch.sales(self.work), EXPECTED)
        self.assertEqual(batch.reject_counts(self.work), {DATES[1]: 1})
        self.assertEqual(batch.reconcile(self.work, DATES[1]), EXPECTED[1])

    def test_corrupt_raw_object_is_rejected_before_publish(self):
        self.publish_dates()
        partition = self.work / "raw" / DATES[0]
        digest = json.loads((partition / "manifest.json").read_text(encoding="utf-8"))["sha256"]
        (partition / f"{digest}.jsonl").write_text("corrupt", encoding="utf-8")
        with self.assertLogs(level="ERROR"):
            with self.assertRaisesRegex(ValueError, "checksum"):
                batch.publish(self.work, DATES[0])
        self.assertEqual(batch.sales(self.work), EXPECTED)

    def test_dimension_joins_and_category_math(self):
        self.publish_dates()
        rows = warehouse.build_warehouse(self.work)
        self.assertEqual(next(row for row in rows if row["city"] == "Bangkok")["gross_sales_cents"], 3000)
        self.assertEqual(next(row for row in rows if row["city"] == "Chiang Mai")["gross_sales_cents"], 1500)
        category_sales = serving.report_rows(self.work, date=DATES[0], category="Electronics")
        self.assertEqual(category_sales[0]["gross_sales_cents"], 2500)

    def test_map_reduce_and_cache(self):
        report = distributed.map_reduce(["P1"] * 8 + ["P2", "P3"])
        self.assertEqual(report["totals"], {"P1": 8, "P2": 1, "P3": 1})
        self.assertEqual(sum(report["records_per_partition"]), 10)
        self.assertEqual(distributed.cache_example()["after_expiry"], (1500, False))

    def test_stream_commit_restart_and_replay(self):
        with self.assertRaisesRegex(RuntimeError, "simulated stream failure"):
            stream.replay_file(self.work, fail_offset=4)
        result = stream.replay_file(self.work)
        self.assertEqual(result["attempt"]["replayed"], 4)
        self.assertEqual(result["counts"], {"accepted": 5, "duplicate": 1, "invalid": 1, "late": 1})
        self.assertEqual([row["views"] for row in result["windows"] if row["finalized"]], [2, 1, 1])
        self.assertEqual(stream.replay_file(self.work)["attempt"], {"replayed": 8})

    def test_monitoring_access_and_activation(self):
        self.publish_dates()
        now = datetime(2099, 1, 1, tzinfo=timezone.utc)
        health = operations.health(self.work, DATES[0], now)
        self.assertTrue(health["stale"])
        self.assertIn("retail_batch_age_seconds", operations.prometheus_text(health))
        self.assertEqual(operations.restricted_view(self.work)[0]["gross_sales_cents"], 3000)
        with self.assertRaises(PermissionError):
            operations.restricted_view(self.work, "customer_id")
        self.assertEqual(len(serving.sync_segment(self.work)), 2)
        with self.assertRaises(RuntimeError):
            serving.sync_segment(self.work, fail=True)
        with database(self.work / "retail.db") as connection:
            self.assertEqual(query(connection, "SELECT COUNT(*) AS rows FROM crm_segment")[0]["rows"], 2)
        request = serving.suppress_customer(self.work, "C1", "test-request")
        self.assertEqual(request, serving.suppress_customer(self.work, "C1", "test-request"))
        self.assertEqual(request["removed"], 1)
        self.assertEqual(serving.sync_segment(self.work), [{"external_id": "C2", "segment": "completed-order"}])

    def test_ml_temporal_split_and_artifact(self):
        rows = ml.examples()
        train_end = max(row["as_of_day"] for row in rows if row["split"] == "train") + ml.HORIZON
        val_start = min(row["as_of_day"] for row in rows if row["split"] == "validation")
        val_end = max(row["as_of_day"] for row in rows if row["split"] == "validation") + ml.HORIZON
        test_start = min(row["as_of_day"] for row in rows if row["split"] == "test")
        self.assertLess(train_end, val_start)
        self.assertLess(val_end, test_start)
        with self.assertRaisesRegex(ValueError, "future activity"):
            ml.feature_at({1, 2}, as_of=1, knowledge_through=2)
        trained = ml.train(self.work)
        model = trained["model_id"]
        self.assertEqual(ml.train(self.work)["model_id"], model)
        self.assertTrue(0 <= ml.score(self.work, model, {"purchases_7d": 2}) <= 1)
        self.assertTrue(ml.detect_drift(self.work, model, [6, 7, 7])["flagged"])
        with self.assertRaises(ValueError):
            ml.score(self.work, model, {"purchases_7d": 8})

    def test_capstone_smoke(self):
        result = capstone(self.work)
        self.assertEqual(result["sales"], EXPECTED)
        self.assertEqual(result["stream"]["counts"]["accepted"], 5)
        self.assertIn("32.50", Path(result["report"]).read_text(encoding="utf-8"))
