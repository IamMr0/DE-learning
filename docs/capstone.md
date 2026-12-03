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

## Week 32 Reproduce and present the project

1. Clone into a clean directory. Follow only the written instructions to seed data, start the required services, run batch, replay the stream, run tests, show the dashboard, and shut down. Document separate run profiles if the services have to run sequentially.
2. Put the architecture, commands, expected results, known limitations, and evidence in `project/README.md`. Include one design decision with measured evidence or an explicit assumption.
3. Record or rehearse a five-minute walkthrough covering source contracts, mart grain, one failure and recovery, and one decision about scale or cost.

**Done when.** A reader can reproduce the same fixture results from the checkout and follow the evidence for each checklist item.

## Completion checklist

- [ ] Setup commands and prerequisites work from a clean checkout using only local resources for the required demo.
- [ ] Two batch dates match independent calculations. A rerun and a failed load preserve valid state until a successful publish.
- [ ] Streaming duplicate, late-event, and restart scenarios produce the documented counts and window results.
- [ ] Unit, integration, smoke, and end-to-end tests are documented. CI reports which of those checks it runs.
- [ ] A read-only user can query published metrics. Restricted raw data is inaccessible to that role.
- [ ] A freshness incident has diagnostic output, a runbook, and recovery evidence.
- [ ] The catalog or documentation connects each metric to grain, source fields, transformations, owner, and freshness.
- [ ] The cloud design estimates costs from stated assumptions and identifies teardown and retention steps.
- [ ] The repo includes a walkthrough, small synthetic fixtures, and the evidence needed to verify the project.
