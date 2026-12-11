# Data Engineering Learning Plan

Follow one dataset from source systems through ingestion, storage, transformation, and serving. By the end, you will be able to build and debug a batch pipeline, explain and demonstrate the failure modes of a streaming pipeline, and show how consumers can trust the data they receive.

The [runnable course](../project/README.md) contains the worked explanations and example code for this schedule. Use this plan to set the pace and record your own evidence.

The [weekly worker guide](weekly-workers.md) gives each week an Orca dispatch scope, prerequisites, a learner deliverable, and acceptance checks.

## Schedule and depth

Allow 32 study weeks at 8–10 hours per week, about 256–320 hours. A typical week uses two hours for reading and notes, four to six for lab work, and two for verification and a short write-up. Continue a week until its checks pass. At four to five hours per week, split each unit across two calendar weeks.

Use the [weekly project pairs](projects/README.md) for the lab and independent build. Budget extra sessions for a first deployment or an unfamiliar service. Reuse the application shell and apply the week's data engineering skill to a different user's problem. For comparison topics, record what each tool does, when you would choose it, and one trade-off that could change your decision. Cloud services can be studied through architecture and cost estimates. Use local containers or files for the required labs and treat live cloud deployments as extensions. The [coverage index](roadmap-coverage.md) maps the source roadmap's branches and named tools to lessons.

## The shared retail platform

Use a fictional online shop. Generate small, repeatable fixtures with a fixed seed and synthetic customer identifiers. Use known expected results for correctness checks, and generate larger datasets for performance labs. Keep only small fixtures and source files in Git. Use a sample configuration file for setup and exclude local secrets and generated data from version control.

| Input | Grain and identifiers | Starting interface |
| --- | --- | --- |
| Customers | One current row per `customer_id`, with `updated_at` | PostgreSQL table or seeded extract |
| Orders | One row per `order_id`, linked to a customer, with `ordered_at`, `updated_at`, and `status` | PostgreSQL table or seeded extract |
| Order items | One row per `(order_id, line_number)`, with `product_id`, `quantity`, and `unit_price` | PostgreSQL table or seeded extract |
| Product catalog | One current row per `product_id`, with `updated_at` | Paged HTTP fixture or local mock API |
| Click events | One event per `event_id`, with `event_time`, `ingested_at`, and event attributes | JSON Lines fixture, then Kafka |

Use UTC timestamps and one currency for the baseline. Define `gross_sales` as the sum of `quantity × unit_price` for completed orders, using fixed-precision decimals. Attribute sales to the UTC order date. Define `completed_orders` as the distinct count of completed `order_id` values. Keep raw records, validated records, rejected records, and serving tables identifiable so you can trace a discrepancy back to its input. Add fixtures for a duplicate event, a late event, an invalid row, a failed extract, and a customer attribute change when the corresponding lesson calls for them.

## Working in this repo

- Start from the worked examples in `project/`. Save your first six weeks of changes, small fixtures, tests, and reproduction notes under `learner/week-NN/` at the repository root. Record the versions you actually use.
- From week 7 onward, use `project/notes/week-NN.md` for week-specific evidence. Build changes in the relevant project module or a separate lab branch. Use a new `--work` directory to experiment with generated data.
- In each weekly note, record the command you ran, input fixture, expected and observed results, and one trade-off or failure you investigated. The evidence can be a test report, reconciliation query, query plan, or recorded recovery run.
- Use a clean checkout before each milestone to check that setup, sample inputs, and reproduction instructions agree.

## Weeks 1 to 6 Foundations

| Lesson | Work to complete |
| --- | --- |
| [Week 1](01-06-foundations.md#week-1-data-engineering-and-the-development-environment) | Set up the workspace and trace how a retail record moves through a data platform. |
| [Week 2](01-06-foundations.md#week-2-python-and-data-structures) | Write and test a Python file parser and aggregator. |
| [Week 3](01-06-foundations.md#week-3-sql-for-data-engineering) | Build a SQL query pack against seeded PostgreSQL tables. |
| [Week 4](01-06-foundations.md#week-4-relational-databases-and-reliability) | Design an operational schema and verify indexes, transactions, and recovery. |
| [Week 5](01-06-foundations.md#week-5-data-sources-and-extraction) | Extract paged API data and a database snapshot into raw storage. |
| [Week 6](01-06-foundations.md#week-6-batch-etl) | Produce a repeatable batch ETL job that reconciles records and sales. |

## Weeks 7 to 32

| Lessons | Prerequisite | Milestone |
| --- | --- | --- |
| [7–12 Storage and modeling](07-12-storage-and-modeling.md) | Reproducible batch run from week 6 | A tested dimensional mart, partitioned Parquet, and a cloud design |
| [13–18 Orchestration and streaming](13-18-orchestration-and-streaming.md) | Tested models and reproducible fixtures | A scheduled backfill and a replayable stream with documented semantics |
| [19–24 Reliability and governance](19-24-reliability-and-governance.md) | Batch and streaming jobs you can run locally | Tested deployment, operational signals, access rules, and lineage |
| [25–28 Serving and ML](25-28-serving-and-ml.md) | Stable marts and data contracts | Dashboard, retry-safe activation export, and reproducible ML data workflow |
| [29–32 Capstone](capstone.md) | Milestones above | A clean-checkout demo, recovery evidence, and a portfolio write-up |

## Reading the source roadmaps

Use the [PDF](data-engineer.pdf) for the original topic tree and the interactive roadmap for linked resources and ongoing updates. Python, Python for Data Analysis, and SQL support the first six weeks. Data Analyst, BI Analyst, AI and Data Scientist, Machine Learning, and MLOps extend the serving and ML lessons. The sequence, hours, project, and choice of tools are curriculum decisions for this repo. [Interactive Data Engineer roadmap](https://roadmap.sh/data-engineer) · [Roadmap topic files](https://github.com/nilbuild/developer-roadmap/tree/master/roadmaps/data-engineer/content)
