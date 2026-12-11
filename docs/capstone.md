# Weeks 29 to 32 Retail Data Platform Capstone

[Runnable capstone walkthrough](course/29-capstone.md) · [Learning plan](learning-plan.md) · [Weeks 25 to 28](25-28-serving-and-ml.md) · [Roadmap coverage](roadmap-coverage.md)

Build a local platform that answers two questions. How much did the shop sell each day, and how many product views arrived in each streaming window? Use the synthetic retail sources and metric definitions from the [learning plan](learning-plan.md). The batch path publishes the sales metrics. The streaming path publishes product views and can be reconciled to the same accepted input in a batch query.

| Path | Flow | Evidence |
| --- | --- | --- |
| Batch | PostgreSQL orders and product API → raw date partitions → validation and staging → dbt mart → dashboard | Reconciled fixture totals, safe backfill, and a chart with the data date |
| Streaming | Synthetic click producer → Kafka → stream processor → window aggregate | Replay, duplicate handling, event-time cutoff, and batch reconciliation |
| Operations | Airflow for batch scheduling, GitHub Actions for checks, read-only BI access, metrics and lineage | Failure and recovery logs, passing CI, and a trace from a metric to source |
| Extensions | Cloud deployment, reverse ETL, or ML batch scoring | Evidence from the corresponding weekly lab or a working capstone integration |

## Week 29 Define the demo and finish the batch path

1. Define your fixture dates, source keys, expected totals, refresh objective, and the roles that can access each layer. Draw an architecture diagram with storage, task boundaries, and owners.
2. Combine the working extractor, raw manifests, PostgreSQL load, dbt models, and Airflow DAG under `project/`. Document sample configuration and select a reproducible runtime for each service.
3. Backfill two dates and rerun one date. Keep the run IDs and before-and-after reconciliation output.

**Done when.** Both dates match independent SQL and the rerun leaves their totals and unique keys intact.

## Week 30 Integrate streaming and serving

1. Wire the Kafka producer, replay fixture, and stream processor to a queryable aggregate. Document partition key, time window, accepted lateness, checkpoint storage, and deduplication horizon.
2. Serve sales from the mart in the dashboard. Show a sample views query or chart with its window semantics. Include earliest and latest data timestamps and a trace from each output to its source.
3. Replay the same input after a controlled restart. Reconcile accepted events and account for every rejected, duplicate, or beyond-cutoff record using the documented classification.

**Done when.** Finalized windows match independent batch reference results, and a dashboard reader can reproduce one metric for a given date or filter.

## Week 31 Test recovery and operations

1. Run test suites and CI checks. Simulate one failed batch load and one streaming interruption. Confirm the previous valid batch output survives and recovery processes the correct interval or offsets.
2. Verify the access matrix, trigger the freshness signal with a deliberately stale fixture, and follow the runbook to recover. Record affected data, diagnostic command, recovery action, and resulting counts.
3. Generate lineage and include the retention and deletion policy for synthetic customer data. Review setup files and example logs for committed credentials or restricted fields.

**Done when.** Someone following your runbook can identify the affected data, recover both paths, and verify the resulting state.

### Run the flash-sale workload

From the repository root, run the scenario with Python 3.12 and SQLite from the standard library. The existing Compose batch profile also runs the same entry point.

```text
python -m project --work .lab/workload workload
python -m project --work .lab/workload workload --scale 2
docker compose --profile batch run --build --rm --no-deps demo workload
```

Each invocation creates a fresh `flash-sale-*` run directory under the work root, or under `/work` in the Compose demo volume. It keeps both generated order snapshots, the raw manifests, `clicks.jsonl`, `retail.db`, and `acceptance.json`. The CLI prints the report and exits nonzero if a result differs from the workload's independently calculated totals. The Python CI job runs the default workload alongside the fixture demo and unit tests.

| Check | Expected at default scale |
| --- | --- |
| Batch correction and rollback | The first publish has 1,000 completed orders and 2,500,000 cents. After extracting the corrected partition, the injected failure preserves those sales and logs one failed run. |
| Batch retry | 1,102 raw lines produce 1,100 accepted, one duplicate, and one rejected. Reconciled sales rise to 1,100 orders and 2,575,000 cents. |
| Burst and interruption | The stream reads 1,000 steady views and then 4,000 views for one hot product. The fault at zero-based offset 3,000 leaves 3,000 accepted offsets committed. The retry replays those 3,000 offsets before processing the remaining 2,005. |
| Event-time cutoff and window totals | After the burst at 10:11 UTC, a view at 10:06 is accepted and one at 10:05:59 is late. The stream records 5,002 accepted, one duplicate, one late, and one invalid. P2 has 1,001 views in the finalized 10:00 window. P1 has 4,001 views in the open 10:10 window. |
| Full replay | All 5,005 offsets report as replayed. Decisions and windows agree with the recovered state. |

For a native run, substitute the printed directory for `RUN_DIR` to inspect the committed state through the ordinary CLI. The stream command below reads the existing summary without processing more offsets.

```text
python -m project --work RUN_DIR sales
python -m project --work RUN_DIR reconcile 2025-01-04
python -m project --work RUN_DIR health 2025-01-04
python -m project --work RUN_DIR stream --source RUN_DIR/clicks.jsonl --stop-after 0
```

`--scale` multiplies ordinary orders, late orders, and both view groups. The five deliberately crafted stream records and two batch anomalies stay fixed. The burst concentrates views at one event time and the replay runs as fast as the local sink permits. Record the report's elapsed times, input size, and resume offsets per second along with the runtime and disk environment. Resume throughput includes both previously committed offsets and new work. This scenario models ordered file delivery into a single local SQLite sink, with a transaction per event and in-memory file reads. It exercises local recovery and reconciliation. Kafka broker recovery, parallel consumers, and production throughput require separate measurements.

Both runs below passed on a Windows 11 laptop with an Intel Core i7-1185G7. Use the timings as observations for those environments.

| Runtime and storage | Scale | Click input | Total seconds | Resume seconds | Full replay seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| Windows, Python 3.15.3, SQLite 3.53.4, local disk | 1 | 5,005 rows, 808,599 bytes | 85.3 | 33.4 | 1.5 |
| Docker Desktop Linux, Python 3.12.16, SQLite 3.46.1, Compose named volume | 2 | 10,005 rows, 1,618,599 bytes | 155.1 | 50.5 | 1.5 |

## Week 32 Reproduce and present the project

1. Clone into a clean directory. Follow only the written instructions to seed data, start the required services, run batch, replay the stream, run tests, show the dashboard, and shut down. Document separate run profiles if the services have to run sequentially.
2. Put the architecture, commands, expected results, known limitations, and evidence in `project/README.md`. Include one design decision with measured evidence or an explicit assumption.
3. Record or rehearse a five-minute walkthrough covering source contracts, mart grain, one failure and recovery, and one decision about scale or cost.

**Done when.** A reader can reproduce the same fixture results from the checkout and follow the evidence for each checklist item.

## Completion checklist

- [ ] Setup commands and prerequisites work from a clean checkout using only local resources for the required demo.
- [ ] Two batch dates match independent calculations. A rerun and a failed load preserve valid state until a successful publish.
- [ ] Streaming duplicate, late-event, and restart scenarios produce the documented counts and window results.
- [ ] The generated flash-sale workload passes batch rollback, stream interruption, and replay acceptance. The report records scale and elapsed time.
- [ ] Unit, integration, smoke, and end-to-end tests are documented. CI reports which of those checks it runs.
- [ ] A read-only user can query published metrics. Restricted raw data is inaccessible to that role.
- [ ] A freshness incident has diagnostic output, a runbook, and recovery evidence.
- [ ] The catalog or documentation connects each metric to grain, source fields, transformations, owner, and freshness.
- [ ] The cloud design estimates costs from stated assumptions and identifies teardown and retention steps.
- [ ] The repo includes a walkthrough, small synthetic fixtures, and the evidence needed to verify the project.
