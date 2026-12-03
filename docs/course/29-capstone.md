# Weeks 29 to 32 Retail Data Platform Capstone

[Course home](../../project/README.md) · [Weeks 25 to 28](25-serving.md) · [Capstone requirements](../capstone.md)

Use a dedicated working directory to keep the reference data separate from your experiments.

```mermaid
flowchart LR
    API[Product catalog] --> RAW[Raw content and manifests]
    ORDER[Orders and lines] --> RAW
    RAW --> LOAD[Transactional validation and publish]
    LOAD --> MART[Sales mart]
    MART --> BI[Read-only reporting]
    EVENT[Click events] --> STREAM[Durable replay and windows]
    STREAM --> VERIFY[Independent aggregate]
    LOAD --> OPS[Run audit and freshness]
```

## Week 29 Backfill and publish the batch path

```text
python -m project --work .lab/capstone catalog
python -m project --work .lab/capstone extract 2025-01-01
python -m project --work .lab/capstone extract 2025-01-02
python -m project --work .lab/capstone publish 2025-01-01
python -m project --work .lab/capstone publish 2025-01-02
python -m project --work .lab/capstone publish 2025-01-02
python -m project --work .lab/capstone warehouse
python -m project --work .lab/capstone sql
python -m project --work .lab/capstone sales
```

The fixture independently reconciles the results below. Compare the portable normalized SQL query with `sales`, which comes from the day-partitioned batch load.

| Date UTC | Raw | Accepted lines | Duplicate lines | Rejected lines | Completed orders | Gross USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2025-01-01 | 4 | 3 | 1 | 0 | 1 | 30.00 |
| 2025-01-02 | 4 | 3 | 0 | 1 | 2 | 32.50 |

For a service-based extension, run the real PostgreSQL extractor from week 5, PostgreSQL and dbt from week 8, and the Airflow DAG from week 13. Compare their results with the portable walkthrough. Record which environment produced each result.

**Portfolio evidence.** Save a source contract, grain diagram, one run ID per date, the rerun record, and an independent query result.

## Week 30 Replay the stream and serve a result

```text
python -m project --work .lab/capstone stream --stop-after 4
python -m project --work .lab/capstone stream
python -m project --work .lab/capstone stream
python -m project --work .lab/capstone report
```

You should see four offsets replay when you resume the partial run and eight replay when you repeat the fully processed input. The stream accounts for five accepted, one duplicate, one invalid, and one late message. The windows below come from SQLite sink state plus an independent aggregation of accepted input.

| UTC start | Product | Views | Finalized |
| --- | --- | ---: | --- |
| 10:00 | P1 | 2 | Yes |
| 10:00 | P2 | 1 | Yes |
| 10:10 | P1 | 1 | Yes |
| 10:20 | P2 | 1 | Open |

Open the sales report and explain how the data date and metric grain affect interpretation. To demonstrate broker-backed ingestion, use the Kafka crash and resume steps from week 16. Keep the result separate from the file replay, which has a different stream identity.

**Portfolio evidence.** Keep the first and resumed offset reports, the aggregate reconciliation, a report image or export, and your event-time and watermark policy.

## Week 31 Recover failed runs and verify access

```text
python -m project --work .lab/capstone publish 2025-01-02 --fail
python -m project --work .lab/capstone reconcile 2025-01-02
python -m project --work .lab/capstone health 2025-01-02 --now 2099-01-01T00:00:00Z
python -m project --work .lab/capstone publish 2025-01-02
python -m project --work .lab/capstone health 2025-01-02
python -m project --work .lab/recovery stream --fail-offset 4
python -m project --work .lab/recovery stream
python -m project --work .lab/capstone access gross_sales_cents
python -m project --work .lab/capstone access customer_id
python -m unittest discover -s project/tests -v
```

Expect nonzero exits for the two injected failures and the restricted column request. The failed batch load keeps the last successful state. The aborted stream rolls back the attempted offset. The forced future clock simulates stale processing, while the final normal-clock health check uses the latest successful run. Use the PostgreSQL role exercise for authorization evidence at the database boundary.

**Portfolio evidence.** Keep the failing run and offset, the recovery commands, expected totals, an access decision, and a source-to-metric lineage trace.

## Week 32 Reproduce and present the project

Once your course and portfolio changes are committed, clone into a new directory and follow the documented startup. Prefer small fixtures and generated artifacts under the ignored working directory. Record runtime versions and any optional services required.

```text
python -m unittest discover -s project/tests -v
python -m project --work .lab/final demo
python -m project --work .lab/final demo
```

Check that the two runs agree on counts, money, and windows. Run IDs change and the replay attempt counts differ because the durable sink already has the records. Open `.lab/final/sales.html`. Save a five-minute walkthrough covering ownership and grain, one trade-off, and one failure with recovery. Use a separate reproducible profile for any optional services you add.

**Portfolio evidence.** Publish reproduction commands, a small architecture diagram, measured correctness or failure evidence, and your stated design assumptions. A reader should be able to trace an order, inspect a replayed event, and explain the outcomes using the repository.
