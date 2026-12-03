"""Airflow 3 DAG. Keep bulk payloads in storage and pass the date between tasks."""

import os
from datetime import timedelta
from pathlib import Path

import pendulum
from airflow.sdk import dag, get_current_context, task
from airflow.timetables.interval import CronDataIntervalTimetable

from project import batch, ingest


@dag(
    dag_id="retail_daily",
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    schedule=CronDataIntervalTimetable("0 0 * * *", timezone="UTC"),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 1, "retry_delay": timedelta(seconds=10)},
)
def retail_daily():
    @task
    def extract_date():
        context = get_current_context()
        logical_date = context["data_interval_start"].date().isoformat()
        work = Path(os.environ["DE_LAB_DIR"])
        ingest.store_catalog(work)
        batch.extract(work, logical_date)
        return logical_date

    @task
    def load_date(logical_date):
        batch.publish(Path(os.environ["DE_LAB_DIR"]), logical_date)
        return logical_date

    @task
    def reconcile_date(logical_date):
        return batch.reconcile(Path(os.environ["DE_LAB_DIR"]), logical_date)

    reconcile_date(load_date(extract_date()))


retail_daily()
