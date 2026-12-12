# Data Engineering Course and Runnable Labs

Build a small retail data platform on the [ten-week schedule](../docs/learning-plan.md) using a library of 32 labs. Read the worked lesson, run its example, then complete the practice change and compare it with the expected behavior. The same synthetic customers, orders, products, and click events recur throughout the course.

## Run the core project

Use Python 3.12 and Git. Run the commands from the repository root. The portable walkthrough uses Python's standard library and SQLite.

```text
python --version
python -m project --work .lab/retail demo
python -m unittest discover -s project/tests -v
```

On Windows, use `py -3.12` in place of `python` if Python is available through the launcher. To use a project environment, run `python -m venv .venv`. In PowerShell, use `.venv\Scripts\python.exe` to invoke it directly. In Bash, use `source .venv/bin/activate` before the commands.

The demo writes checksummed raw data, a SQLite database, and `.lab/retail/sales.html`. Expect USD 30.00 and USD 32.50 on the two fixture dates. The click stream records five accepted events, one duplicate, one late event, and one invalid row. The report uses only synthetic data. The working directory is ignored by Git.

Run `python -m project --work .lab/workload workload` for the generated flash-sale scenario. It checks a late batch correction, stream recovery during the burst, the event-time cutoff, and full replay. The run writes its counts and timings to `acceptance.json`. [Flash-sale workload steps](../docs/capstone.md#run-the-flash-sale-workload)

## Worked lessons

| Lab IDs | What you will run |
| --- | --- |
| [1–6 Foundations](../docs/course/01-foundations.md) | Shell and HTTP, Python and pandas, database queries, incremental collection, transactional ETL |
| [7–12 Storage and models](../docs/course/07-storage.md) | Type 2 dimensions, dbt, Parquet and Delta, cache consistency, cloud cost and design |
| [13–18 Processing](../docs/course/13-processing.md) | Airflow, MapReduce, Spark, Kafka, stream windows and replay, CDC, containers and Kubernetes |
| [19–24 Operations and governance](../docs/course/19-operations.md) | Test and CI jobs, Terraform, Prometheus, read-only access and encryption, contracts, lineage, deletion |
| [25–28 Serving and ML](../docs/course/25-serving.md) | Sales report and Streamlit, retry-safe activation, temporal features, model tracking, scoring and drift |
| [29–32 Capstone](../docs/course/29-capstone.md) | Backfill, independent reconciliation, replay and recovery, evidence and reproduction |

Use the [tool and design comparisons](../docs/course/tools.md) for alternative languages, engines, and platforms. Use the [roadmap coverage index](../docs/roadmap-coverage.md) to find a topic by name and the [ten-week plan](../docs/learning-plan.md) to track milestones. Service integrations have separate setup commands in their lessons so you can run them when you reach that topic.

## Reading the code

| Entry point | What to follow |
| --- | --- |
| [CLI](./__main__.py) | Arguments and how the capstone calls each stage |
| [Fixtures](./fixtures/order_lines.csv) and [SQL queries](./sql/queries.sql) | Input identifiers, table grain, and an independent expected sales calculation |
| [Catalog extraction](./ingest.py), [batch ETL](./batch.py), and [warehouse](./warehouse.py) | Retries, checksums, exact money, transactional publication, and point-in-time dimension joins |
| [Stream processor](./stream.py) | Offset persistence, event deduplication, watermark behavior, and batch reconciliation |
| [Operations](./operations.py), [serving](./serving.py), and [ML](./ml.py) | Freshness, data contracts, restricted reads, reverse ETL, and model versioning |
| [Tests](./tests/test_course.py) | Expected counts and failures you can reproduce |

Keep one note for each week with the command, your input change, your predicted result, the observed result, and the reason for any difference.
