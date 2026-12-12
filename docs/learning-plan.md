# Ten-week data engineering learning plan

Budget **18–24 hours per week, or 180–240 hours total** for the intensive track. This is a planning estimate. Allow extra setup time for unfamiliar services. Each week has one worked retail pipeline and a separate product you build for a different user. The estimate assumes basic Python, SQL and Git, plus reuse of the Next.js shell and fixture helpers. If those tools are new, use the [foundation exercises](01-06-foundations.md) as needed.

## Tools to prepare before each milestone

Use Python 3.12 if you want one Python version for the full course. The portable labs also run on newer versions. Check tools in the shell where you will run the project, especially when switching from Windows to WSL.

| Before | Readiness check | First use |
| --- | --- | --- |
| Week 1 | Run `git --version`, `python --version`, `node --version` (24.x) and `npm --version`. Publish Lab 1 and open its page. | [Week 1 quickstart](../README.md#run-week-1) |
| Weeks 2–4 | Run `docker info` and `docker compose version`; start the course PostgreSQL instance and run its fixture query. Before Week 4, install the dbt PostgreSQL adapter and run `dbt debug --project-dir project/transform --profiles-dir project/transform` from the repository root. | [PostgreSQL and dbt setup](course/07-storage.md#week-8-dbt-and-incremental-transformations) |
| Weeks 5–6 | In Linux or WSL, create the separate Python 3.12 Airflow environment using the lesson's constraints. Check `airflow version`, `terraform version` or `tofu version`, then `java -version` (17+), `kind version` and `kubectl version --client` before the Spark and Kubernetes labs. | [Airflow environment](course/13-processing.md#week-13-scheduling-retries-and-backfills) · [Infrastructure as code](course/19-operations.md#week-20-infrastructure-as-code) · [Spark](course/13-processing.md#week-15-spark-execution-plans) |
| Weeks 7–10 | Install the pinned Kafka client in the drill environment. Check that Compose can start the broker in Week 7 and the isolated Prometheus stack in Week 8. Install the serving and ML packages when you reach their lessons. Retain the runtime versions with the release evidence. | [Kafka runbook](projects/week-16.md#required-production-drill--kafka-consumer-recovery) · [On-call runbook](projects/week-23.md#required-on-call-production-drill) · [Serving and ML setup](course/25-serving.md) |

## The ten project pairs

| Study week | Worked lab and independent brief | Your build | Evidence to finish the week |
| --- | --- | --- | --- |
| 1 | [Source handoff and Python · Lab 1](projects/week-01.md) | Library drop-box handoff | Count 2 North returns and 1 South return. A bad header leaves the last good snapshot available. |
| 2 | [SQL and relational grain · Lab 3](projects/week-03.md) | Ferry route occupancy | Reconcile 2 boarded bookings and 7 passengers. Include the scheduled route with zero bookings. |
| 3 | [Ingestion and batch ETL · Lab 6](projects/week-06.md) | Water utility meter imports | Replay a failed correction. Day 2 changes from 100 to 80 liters while day 1 stays at 100. |
| 4 | [Warehouse modeling and dbt · Lab 8](projects/week-08.md) | Support response-time mart | Reprocess a late correction. The day-two average changes from 30 to 25 minutes and agrees with a full refresh. |
| 5 | [Orchestration and backfills · Lab 13](projects/week-13.md) | Workshop attendance backfill | Recover a missing daily file, backfill only its interval, and verify the two daily counts are 2 and 1. |
| 6 | [Distributed batch processing · Lab 15](projects/week-15.md) | Bike-share station usage | Compare two PySpark join plans on 100,000 trips. Reconcile 90,000 central and 10,000 outer trips with SQL. |
| 7 | [Streaming and replay · Lab 16](projects/week-16.md) | Repair dispatch event log | Restart after the sink commit. Account for all 8 messages as 6 accepted IDs, 1 duplicate and 1 malformed record. |
| 8 | [Quality, contracts and governance · Lab 23](projects/week-23.md) | Recycling scale-ticket contract monitor | Publish 200 kg. Quarantine a bad weight, preserve the last valid total and trace it to the accepted batch. |
| 9 | [Serving and metric design · Lab 25](projects/week-25.md) | Bike-share fee dashboard | Reconcile 650 cents and 2 rides. Compare a filtered API response with the dashboard and verify its empty state. |
| 10 | [Release and recovery capstone · Lab 32](projects/week-32.md) | Neighborhood snow-clearance tracker | Reproduce 1,000 cleared meters across 2 segments from a clean checkout. Corrupt a staged release, recover, and verify the same total. |

## How to use a study week

Each week has three required parts. Spend 8–10 hours on the original project pair, 4–5 hours on the [roadmap topics and comparisons](roadmap-by-week.md), and 6–9 hours running and documenting the [production exercise](production-exercises.md). The time estimates in the individual project briefs cover the project pair. Sign off the week after all three parts pass. Open the linked brief for its source fixture, data contract, persistence, API, UI and release checks. Save your independent code and evidence under `learner/week-NN/`, using the **study week** number. Reuse the shared shell and last week's deployment setup.

Use the **lab ID** in Python commands and Studio URLs. For example, study week 2 uses Lab 3. Run `python -m project.weeks --lab 3` from the repository root and open `/weeks/3` in Studio. Individual lesson files, the API and the coverage audit use the original 1–32 lab numbering.

Use synthetic fixtures and local services for the operating exercises. The intensive track includes PostgreSQL/dbt, Airflow, a policy-enforcing object store, PySpark, kind, Kafka and Prometheus. Record where you ran each service, its version, its workload and what happened after the fault. The tool comparisons cover alternative engines and managed products. A local exercise provides evidence for the local deployment profile.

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

## Required weekly production work

| Study week | Supporting lab IDs | Production exercise | Evidence |
| --- | --- | --- | --- |
| 1 | [2](projects/week-02.md) | [Source outage and replay](production-exercises.md#week-1) | Break the source handoff, restore the feed, and reconcile duplicates and rejects. |
| 2 | [4](projects/week-04.md) | [Transaction failure and restore](production-exercises.md#week-2) | Reject a partial write, restore an isolated database and reconcile it with the source. |
| 3 | [5](projects/week-05.md) | [Interrupted incremental extraction](production-exercises.md#week-3) | Resume a paged source from a tied cursor and replay a corrected date without duplicates. |
| 4 | [7](projects/week-07.md), [10](projects/week-10.md), [11](projects/week-11.md) | [Historical correction and reconciliation](production-exercises.md#week-4) | Backfill a changed dimension and mart, reconcile full and incremental results, and test cache expiry. |
| 5 | [12](projects/week-12.md), [20](projects/week-20.md) | [Cloud access and workflow recovery](production-exercises.md#week-5) | Verify scoped object access, repair infrastructure drift and recover one Airflow interval. |
| 6 | [9](projects/week-09.md), [14](projects/week-14.md), [18](projects/week-18.md) | [Skew and cluster job recovery](production-exercises.md#week-6) | Measure a skewed Spark join, inspect its plan, and recover a failed Kubernetes Job. |
| 7 | [17](projects/week-17.md), [30](projects/week-30.md) | [Kafka consumer failover](production-exercises.md#week-7) | Observe reassignment across two partitions, drain lag and reconcile the sink after a crash. |
| 8 | [21](projects/week-21.md), [22](projects/week-22.md), [24](projects/week-24.md) | [Freshness alert and safe restore](production-exercises.md#week-8) | Detect and clear a freshness alert, then enforce access and replay a deletion after restore. |
| 9 | [26](projects/week-26.md), [27](projects/week-27.md), [28](projects/week-28.md) | [Downstream delivery and model rollback](production-exercises.md#week-9) | Replay a lost acknowledgment, check point-in-time features and roll back a drifting model. |
| 10 | [19](projects/week-19.md), [29](projects/week-29.md), [31](projects/week-31.md) | [Release rollback under load](production-exercises.md#week-10) | Reconcile the flash-sale workload, promote an artifact, break the release and restore the last good version. |

Complete the assigned probes from the supporting labs within the same week. Their separate independent project briefs provide extra portfolio builds. The ten primary project pairs remain the required independent builds.

Use the [roadmap topic assignments](roadmap-by-week.md) to check each topic's study week, expected depth and evidence, and the [worker guide](weekly-workers.md) for review. The [coverage index](roadmap-coverage.md) describes the examples and service profiles available across the library.
