# Weekly learning workers

Use one `gpt-6.2-sol` Orca coach for each of the [ten study weeks](learning-plan.md). The learner builds and operates the independent project. The coach reviews the independent build, the [assigned roadmap topics](roadmap-by-week.md), and the [required production exercise](production-exercises.md) each week.

| Study week | Worker | Effort | Brief | Project evidence | Required operations evidence |
| --- | --- | --- | --- | --- | --- |
| 1 | Setup and ingestion coach | medium | [Lab 1 · Library drop-box handoff](projects/week-01.md) | Count 2 North returns and 1 South return. A bad header leaves the last good snapshot available. | [Source outage and replay](production-exercises.md#week-1) |
| 2 | SQL reviewer | medium | [Lab 3 · Ferry route occupancy](projects/week-03.md) | Reconcile 2 boarded bookings and 7 passengers. Include the scheduled route with zero bookings. | [Transaction failure and restore](production-exercises.md#week-2) |
| 3 | Batch reliability reviewer | high | [Lab 6 · Water utility meter imports](projects/week-06.md) | Replay a failed correction. Day 2 changes from 100 to 80 liters while day 1 stays at 100. | [Interrupted incremental extraction](production-exercises.md#week-3) |
| 4 | Analytics engineer | high | [Lab 8 · Support response-time mart](projects/week-08.md) | Reprocess a late correction. The day-two average changes from 30 to 25 minutes and agrees with a full refresh. | [Historical correction and reconciliation](production-exercises.md#week-4) |
| 5 | Workflow reviewer | high | [Lab 13 · Workshop attendance backfill](projects/week-13.md) | Recover a missing daily file, backfill only its interval, and verify the two daily counts are 2 and 1. | [Cloud access and workflow recovery](production-exercises.md#week-5) |
| 6 | Spark performance coach | high | [Lab 15 · Bike-share station usage](projects/week-15.md) | Compare two PySpark join plans on 100,000 trips. Reconcile 90,000 central and 10,000 outer trips with SQL. | [Skew and cluster job recovery](production-exercises.md#week-6) |
| 7 | Streaming reviewer | high | [Lab 16 · Repair dispatch event log](projects/week-16.md) | Restart after the sink commit. Account for all 8 messages as 6 accepted IDs, 1 duplicate and 1 malformed record. | [Kafka consumer failover](production-exercises.md#week-7) |
| 8 | Data quality reviewer | high | [Lab 23 · Recycling scale-ticket contract monitor](projects/week-23.md) | Publish 200 kg. Quarantine a bad weight, preserve the last valid total and trace it to the accepted batch. | [Freshness alert and safe restore](production-exercises.md#week-8) |
| 9 | Analytics product reviewer | medium | [Lab 25 · Bike-share fee dashboard](projects/week-25.md) | Reconcile 650 cents and 2 rides. Compare a filtered API response with the dashboard and verify its empty state. | [Downstream delivery and model rollback](production-exercises.md#week-9) |
| 10 | Release and recovery reviewer | high | [Lab 32 · Neighborhood snow-clearance tracker](projects/week-32.md) | Reproduce 1,000 cleared meters across 2 segments from a clean checkout. Corrupt a staged release, recover, and verify the same total. | [Release rollback under load](production-exercises.md#week-10) |

## Dispatch template

Use the [weekly handoff](projects/README.md#weekly-handoff) to review the learner's own fixture, API, UI and recovery evidence.

Save the following prompt as a spec file, substituting the study week, lab ID, brief path and check from the table. From the repository's Orca workspace, dispatch one worker using its listed effort.

```sh
orca orchestration worker-start --environment local --worktree current --agent codex --model gpt-6.2-sol --effort <medium-or-high> --task-title "Study week NN" --spec-file "<path-to-spec>"
```

```text
Coach study week NN, lab ID LL. Read the linked project brief and docs/learning-plan.md.
Help me run the worked pipeline and trace one input to the API and UI.
I will build the independent project under learner/week-NN/ and run its failure drill.
Review the fixture, persisted output, API and rendered result against the week's acceptance check.
Use the matching rows in docs/roadmap-by-week.md and docs/production-exercises.md. Review the fault, recovery and independent reconciliation before sign-off. Record comparisons separately from actual service runs. Use the 18–24 hour weekly budget.
```

## Reference assignments for the 32-lab library

In the entries below, “Week” and prerequisite numbers refer to the original lab IDs. Use these detailed assignments to support the project and drill assigned to the current study week. The table above defines the accelerated schedule.

## Week 1 Development environment

[Worked lesson](course/01-foundations.md#week-1-the-role-and-development-tools) · [Assignment](01-06-foundations.md#week-1-data-engineering-and-the-development-environment) · [Project example](../project/fixtures) · [Git review and conflict resolution](roadmap-coverage.md#week-1-git-review-and-conflict-resolution) · [Worked and independent projects](projects/week-01.md)

- **Prerequisites.** Git, Python 3.12, a terminal, and the retail fixtures.
- **Worker scope (medium).** Setup coach. Guide shell pipelines, a loopback HTTP lab, Git staging, and an ownership trace.
- **Learner deliverable.** Save setup commands and a source-to-sales diagram in learner/week-01/setup.md and learner/week-01/lifecycle.md.
- **Acceptance evidence.** A fresh shell counts three data rows and records HTTP 200, HTTP 404, and a connection failure after shutdown. The diagram traces one order and names its handoff owners.

## Week 2 Python and tabular data

[Worked lesson](course/01-foundations.md#week-2-python-collections-and-tabular-data) · [Assignment](01-06-foundations.md#week-2-python-and-data-structures) · [Project example](../project/events.py) · [Worked and independent projects](projects/week-02.md)

- **Prerequisites.** Week 1 environment and click fixture workflow. Install pandas for the comparison.
- **Worker scope (medium).** Python tutor. Review streaming validation, reasoned rejects, ID deduplication, lookup joins, and collection costs.
- **Learner deliverable.** Build learner/week-02/parse_events.py with small fixtures, tests, and notes on pandas and list-versus-set timings.
- **Acceptance evidence.** Two runs agree. Raw rows equal unique accepted plus rejected plus duplicates. Test five input cases, reconcile pandas counts, and time membership at 1,000 and 100,000 IDs.

## Week 3 SQL queries

[Worked lesson](course/01-foundations.md#week-3-sql-query-construction) · [Assignment](01-06-foundations.md#week-3-sql-for-data-engineering) · [Project example](../project/sql/queries.sql) · [Worked and independent projects](projects/week-03.md)

- **Prerequisites.** Week 1 environment, Week 2 familiarity with record keys, seeded PostgreSQL, and the course sales definitions.
- **Worker scope (medium).** SQL reviewer. Check join grain, NULL handling, date spine, aggregation, and deterministic windows.
- **Learner deliverable.** Save SQL and expected query outputs under learner/week-03/sql/. Keep the sales query as the independent batch reference.
- **Acceptance evidence.** Fresh seed returns 3,000 and 3,250 cents with one and two completed orders respectively. C3 has zero orders and average order values are 3,000 and 1,625 cents.

## Week 4 Relational reliability

[Worked lesson](course/01-foundations.md#week-4-transactions-indexes-and-database-design) · [Assignment](01-06-foundations.md#week-4-relational-databases-and-reliability) · [Project example](../project/sql/check_postgres.sql) · [CAP during a partition](roadmap-coverage.md#week-4-cap-during-a-partition) · [Worked and independent projects](projects/week-04.md)

- **Prerequisites.** Week 3 schema and SQL reference, local PostgreSQL, and two database sessions.
- **Worker scope (high).** Database reliability coach. Review normalization, constraints, query plans, transaction visibility, and restore.
- **Learner deliverable.** Save learner/week-04/schema.sql, an ER diagram, before-and-after plans, lock observations, and dump/restore commands.
- **Acceptance evidence.** Record rejected duplicate and foreign keys, a rollback with no partial order, and restored counts and sales matching the source. Explain the measured plan choice.

## Week 5 Source extraction

[Worked lesson](course/01-foundations.md#week-5-source-contracts-http-and-snapshots) · [Assignment](01-06-foundations.md#week-5-data-sources-and-extraction) · [Project example](../project/ingest.py) · [Log mobile and IoT collection](roadmap-coverage.md#week-5-log-mobile-and-iot-collection) · [Worked and independent projects](projects/week-05.md)

- **Prerequisites.** Weeks 2 and 4 validation and database setup, local paged HTTP fixture, and PostgreSQL client dependencies.
- **Worker scope (high).** Ingestion reviewer. Guide pagination, bounded retries, consistent snapshots, compound checkpoints, and raw durability.
- **Learner deliverable.** Save extractors, fixtures, a manifest, and learner/week-05/source-contracts.md for the catalog and order snapshot.
- **Acceptance evidence.** All pages appear once, both tied timestamps survive, and checksum and count match. A terminal failure leaves the checkpoint unchanged and a retry extracts the expected IDs.

## Week 6 Repeatable batch ETL

[Worked lesson](course/01-foundations.md#week-6-repeatable-batch-etl) · [Assignment](01-06-foundations.md#week-6-batch-etl) · [Project example](../project/batch.py) · [Worked and independent projects](projects/week-06.md)

- **Prerequisites.** Week 5 dated manifests and raw rows, Week 3 independent SQL, and Docker Compose PostgreSQL for the service lab.
- **Worker scope (high).** Batch reliability coach. Review deterministic validation, transactional publish, date isolation, and ETL versus ELT.
- **Learner deliverable.** Save the pipeline, tests, Compose setup, and reproduction note under learner/week-06/.
- **Acceptance evidence.** Each reference date reconciles four raw lines to three accepted and one duplicate or reject. Rerun preserves counts and sales. Injected pre-commit failure preserves the last valid state and backfill leaves the other date intact.

## Week 7 Dimensional modeling

[Worked lesson](course/07-storage.md#week-7-dimensional-modeling-and-slowly-changing-dimensions) · [Assignment](07-12-storage-and-modeling.md#week-7-dimensional-modeling-and-warehousing) · [Project example](../project/warehouse.py) · [Worked and independent projects](projects/week-07.md)

- **Prerequisites.** Week 6 published order lines and reconciled daily totals.
- **Worker scope (medium).** Warehouse model reviewer. Guide fact grain, Type 1 correction, Type 2 intervals, as-of joins, and unknown dimensions.
- **Learner deliverable.** Produce model SQL, star and snowflake diagrams, and a grain and metric dictionary under project/warehouse/.
- **Acceptance evidence.** Historical and new orders select their expected customer versions, overlap count is zero, and daily totals match Week 6.

## Week 8 dbt transformations

[Worked lesson](course/07-storage.md#week-8-dbt-and-incremental-transformations) · [Assignment](07-12-storage-and-modeling.md#week-8-dbt-and-transformation-quality) · [Project example](../project/transform) · [Worked and independent projects](projects/week-08.md)

- **Prerequisites.** Week 7 fact/mart definitions, initialized local PostgreSQL, and dbt-postgres.
- **Worker scope (high).** Transformation reviewer. Guide source declarations, staging, tests, incremental keys and late corrections.
- **Learner deliverable.** Extend project/transform/ with the quality checks, incremental exercise and generated docs evidence.
- **Acceptance evidence.** Clean build passes and a broken key fails its test. After correcting O4 line 2, January 2 reaches 3,350 cents while January 1 stays at 3,000. Full refresh matches incremental keys, counts and totals.

## Week 9 Files and object storage

[Worked lesson](course/07-storage.md#week-9-files-object-storage-and-query-plans) · [Assignment](07-12-storage-and-modeling.md#week-9-files-and-object-storage) · [Project example](../project/integrations/parquet_lab.py) · [Worked and independent projects](projects/week-09.md)

- **Prerequisites.** Week 2 validated events and DuckDB with PyArrow.
- **Worker scope (medium).** Storage lab coach. Review UTC partitions, query projection, compatible schema changes, and raw/validated/rejected prefixes.
- **Learner deliverable.** Save lake scripts, schema cases, and a benchmark with file sizes, plans and query times at two fixture sizes.
- **Acceptance evidence.** Equivalent CSV and Parquet results match. A date filter identifies scanned partitions, an optional column passes, and a conflicting type fails the compatibility check.

## Week 10 Warehouse and lakehouse design

[Worked lesson](course/07-storage.md#week-10-warehouses-lakes-table-formats-and-ownership) · [Assignment](07-12-storage-and-modeling.md#week-10-warehouse-lakehouse-and-data-architectures) · [Project example](../project/integrations/delta_lab.py) · [Managed warehouse query](roadmap-coverage.md#week-10-managed-warehouse-query) · [Worked and independent projects](projects/week-10.md)

- **Prerequisites.** Weeks 7–9 marts and files, plus Delta dependencies or a documented Week 15 deferral.
- **Worker scope (high).** Architecture reviewer. Compare ownership, correction paths, atomic publication, snapshot access, portability, and cost.
- **Learner deliverable.** Save two architecture diagrams, a decision record, and a snapshot lab or a metadata trace with a Week 15 follow-up.
- **Acceptance evidence.** Both diagrams trace one correction to serving and mark its commit boundary. Query old and new versions with different expected values by Week 15.

## Week 11 NoSQL access patterns

[Worked lesson](course/07-storage.md#week-11-nosql-and-access-patterns) · [Assignment](07-12-storage-and-modeling.md#week-11-nosql-and-access-patterns) · [Project example](../project/distributed.py) · [Document store access pattern](roadmap-coverage.md#week-11-document-store-access-pattern) · [Worked and independent projects](projects/week-11.md)

- **Prerequisites.** Week 5 catalog and update contract. Use local Redis or another local NoSQL lab option.
- **Worker scope (medium).** Storage reviewer. Check lookup keys, TTL and stale writes, and model an alternative access pattern.
- **Learner deliverable.** Save a product lookup script and decision matrix covering a second database family under project/storage/.
- **Acceptance evidence.** Demonstrate hit, stale update or invalidation, and source fallback after expiry or eviction. Identify a hot key and a transactional use case that needs PostgreSQL.

## Week 12 Cloud workload mapping

[Worked lesson](course/07-storage.md#week-12-cloud-architecture-and-cost) · [Assignment](07-12-storage-and-modeling.md#week-12-cloud-computing-and-provider-mapping) · [Project example](../project/integrations/cloud_estimate.py) · [Cloud storage and IAM](roadmap-coverage.md#week-12-cloud-storage-and-iam) · [Worked and independent projects](projects/week-12.md)

- **Prerequisites.** Weeks 6–11 pipeline, storage benchmarks, and architecture assumptions.
- **Worker scope (high).** Cloud design reviewer. Map the same local workload to AWS, Azure, and Google Cloud with IAM, network, monitoring, and failure boundaries.
- **Learner deliverable.** Save a three-provider mapping, diagram, and cost worksheet with region, volume, frequency, rates, retention, and cleanup.
- **Acceptance evidence.** Every component has an owner and service or design change. A reader can recompute costs and identify effects of one worker loss and one zone loss.

## Week 13 Workflow orchestration

[Worked lesson](course/13-processing.md#week-13-scheduling-retries-and-backfills) · [Assignment](13-18-orchestration-and-streaming.md#week-13-workflow-orchestration-with-airflow) · [Project example](../project/orchestration/retail_daily.py) · [Airflow and dbt handoff](roadmap-coverage.md#week-13-airflow-and-dbt-handoff) · [Worked and independent projects](projects/week-13.md)

- **Prerequisites.** Weeks 6 and 8 batch and dbt checks, Python/Airflow environment, and a test database.
- **Worker scope (high).** Orchestration reviewer. Guide logical intervals, task retries, durable artifact pointers and upstream failure propagation.
- **Learner deliverable.** Save the DAG, local setup, and two-date backfill and retry logs under project/orchestration/.
- **Acceptance evidence.** Both dates match independent SQL. A repeated date preserves keys and totals. Failed extraction blocks publication, and failed publication blocks reconciliation. A targeted rerun restores the expected result.

## Week 14 MapReduce and skew

[Worked lesson](course/13-processing.md#week-14-clusters-hadoop-and-mapreduce) · [Assignment](13-18-orchestration-and-streaming.md#week-14-distributed-systems-and-hadoop) · [Project example](../project/distributed.py) · [HDFS and YARN](roadmap-coverage.md#week-14-hdfs-and-yarn) · [Worked and independent projects](projects/week-14.md)

- **Prerequisites.** Week 2 event aggregation and the seeded retail click workload.
- **Worker scope (medium).** Distributed systems tutor. Review partitioning, shuffle, HDFS/YARN roles, and partial task output.
- **Learner deliverable.** Save a map/reduce simulation, cluster diagram, and balanced-versus-hot-key partition counts.
- **Acceptance evidence.** Partition counts sum to input, the hottest partition is identifiable, and retry after partial output matches the single-process total.

## Week 15 Distributed batch with Spark

[Worked lesson](course/13-processing.md#week-15-spark-execution-plans) · [Assignment](13-18-orchestration-and-streaming.md#week-15-distributed-batch-with-pyspark) · [Project example](../project/integrations/spark_batch.py) · [Spark on multiple executors](roadmap-coverage.md#week-15-spark-on-multiple-executors) · [Worked and independent projects](projects/week-15.md)

- **Prerequisites.** Weeks 9 and 14 Parquet and skew workloads, PySpark and a compatible Java runtime, and any deferred Week 10 snapshot.
- **Worker scope (high).** Performance reviewer. Guide event/product joins, shuffle and broadcast plans, and file layout trade-offs.
- **Learner deliverable.** Save the Spark job, seeded skew generator, and benchmark comparing plans, runtime and output file counts at two sizes.
- **Acceptance evidence.** Spark matches DuckDB or SQL on the same input. Both plans identify shuffle or broadcast boundaries, and any deferred Week 10 snapshot is verified.

## Week 16 Kafka messaging

[Worked lesson](course/13-processing.md#week-16-messaging-and-kafka-offsets) · [Assignment](13-18-orchestration-and-streaming.md#week-16-messaging-and-kafka) · [Project example](../project/integrations/kafka_lab.py) · [Kafka partitions and resume](roadmap-coverage.md#week-16-kafka-partitions-and-resume) · [Worked and independent projects](projects/week-16.md)

- **Prerequisites.** Week 2 stable event IDs, Docker Compose Kafka and its Python client, and a durable test sink.
- **Worker scope (high).** Messaging reliability coach. Check partition key, group behavior, malformed routing and sink-before-offset commits.
- **Learner deliverable.** Save producer and consumer code, event schema and a crash/replay report under project/streaming/.
- **Acceptance evidence.** Two groups read the expected fixture. Capture partition assignments for a multi-partition topic. Crash after sink commit, then replay to one durable record per valid ID with malformed records accounted for.

## Week 17 Event-time processing and CDC

[Worked lesson](course/13-processing.md#week-17-event-time-windows-and-cdc) · [Assignment](13-18-orchestration-and-streaming.md#week-17-stream-processing-and-change-data-capture) · [Project example](../project/stream.py) · [Hybrid correction and source CDC](roadmap-coverage.md#week-17-hybrid-correction-and-source-cdc) · [Worked and independent projects](projects/week-17.md)

- **Prerequisites.** Week 16 event contract and offset exercise, Week 15 reference aggregation, and a checkpointable processor.
- **Worker scope (high).** Stream processing reviewer. Guide window boundaries, watermark cutoff, deduplication horizon and snapshot/log continuity.
- **Learner deliverable.** Save the window job, cutoff fixtures, restart logs and CDC insert/update/delete notes.
- **Acceptance evidence.** Test on-time, within-budget, exact-cutoff, beyond-cutoff and duplicate input. Restart preserves finalized results against a batch reference. Snapshot plus changes yields the expected current state.

## Week 18 Container and Kubernetes jobs

[Worked lesson](course/13-processing.md#week-18-containers-and-cluster-orchestration) · [Assignment](13-18-orchestration-and-streaming.md#week-18-docker-and-kubernetes) · [Project example](../project/deploy/job.yml) · [Kubernetes service readiness](roadmap-coverage.md#week-18-kubernetes-service-readiness) · [Worked and independent projects](projects/week-18.md)

- **Prerequisites.** Week 6 runnable batch job, Docker, kind and kubectl.
- **Worker scope (high).** Deployment coach. Review image version, runtime config and concurrent publish boundaries.
- **Learner deliverable.** Save a versioned image recipe, Compose and Job configuration, and failure diagnosis under project/deploy/.
- **Acceptance evidence.** Compose and kind Job produce identical totals. A missing setting causes Job failure visible in events or logs. Corrected config completes and the note distinguishes a Job failure from readiness.

## Week 19 Testing and CI/CD

[Worked lesson](course/19-operations.md#week-19-testing-cicd-and-experiments) · [Assignment](19-24-reliability-and-governance.md#week-19-testing-and-cicd) · [Project example](../project/tests/test_course.py) · [Artifact promotion and rollback](roadmap-coverage.md#week-19-artifact-promotion-and-rollback) · [Worked and independent projects](projects/week-19.md)

- **Prerequisites.** Week 18 packaged lab, Weeks 6 and 17 reference outputs, and the workflow and test harness.
- **Worker scope (high).** Release quality reviewer. Guide unit, DB, end-to-end, smoke, load and experiment-data checks.
- **Learner deliverable.** Save regression tests, CI mapping, two-size throughput results and a rollback checklist.
- **Acceptance evidence.** Bad fixture fails the intended CI check, corrected fixture passes, and end-to-end results match SQL. Report load runtime and throughput and flag defects in synthetic A/B assignment.

## Week 20 Infrastructure as code

[Worked lesson](course/19-operations.md#week-20-infrastructure-as-code) · [Assignment](19-24-reliability-and-governance.md#week-20-infrastructure-as-code) · [Project example](../project/infra) · [Worked and independent projects](projects/week-20.md)

- **Prerequisites.** Week 12 provider design and Terraform or OpenTofu with an isolated local workspace.
- **Worker scope (medium).** Infrastructure lab coach. Review modules, state, drift and environment boundaries.
- **Learner deliverable.** Save local lab configuration and a dev/prod bucket-and-role design under project/infra/.
- **Acceptance evidence.** Format and validation pass, post-apply plan is empty, drift is visible after an external change, and teardown removes the local lab resource.

## Week 21 Monitoring and incident response

[Worked lesson](course/19-operations.md#week-21-observability-freshness-and-incident-response) · [Assignment](19-24-reliability-and-governance.md#week-21-monitoring-and-incident-response) · [Project example](../project/observability) · [Worked and independent projects](projects/week-21.md)

- **Prerequisites.** Weeks 13 and 19 runnable jobs and checks, timestamped audit output and the monitoring lab.
- **Worker scope (high).** Incident response coach. Review run IDs, freshness objective, metrics, alert routing and targeted recovery.
- **Learner deliverable.** Save metrics, alert/query, runbook and incident timeline under project/observability/.
- **Acceptance evidence.** Missing and failed runs expose the expected signal. Link an affected partition and run ID to logs, then show the same objective recovers after rerun and reconciliation.

## Week 22 Data security and access

[Worked lesson](course/19-operations.md#week-22-identity-encryption-and-data-protection) · [Assignment](19-24-reliability-and-governance.md#week-22-data-security-and-access-control) · [Project example](../project/sql/access.sql) · [Authentication masking and tokenization](roadmap-coverage.md#week-22-authentication-masking-and-tokenization) · [Worked and independent projects](projects/week-22.md)

- **Prerequisites.** Weeks 7 and 18 serving boundaries, local PostgreSQL and synthetic identities.
- **Worker scope (high).** Data access reviewer. Guide grants, restricted views, masking or tokenization, and secrets/encryption boundaries.
- **Learner deliverable.** Save grant scripts, identity matrix, access test, and encryption and audit design under project/security/.
- **Acceptance evidence.** Record permitted BI sales read, rejected raw read and rejected mart write at the database boundary. Check BI outputs and logs for zero restricted fields.

## Week 23 Contracts and lineage

[Worked lesson](course/19-operations.md#week-23-contracts-quality-metadata-and-lineage) · [Assignment](19-24-reliability-and-governance.md#week-23-data-governance-quality-and-lineage) · [Project example](../project/governance) · [Runtime lineage and interoperability](roadmap-coverage.md#week-23-runtime-lineage-and-interoperability) · [Worked and independent projects](projects/week-23.md)

- **Prerequisites.** Weeks 5, 8, and 21 source contracts, models and operational signals, plus Week 22 field classifications.
- **Worker scope (high).** Governance reviewer. Guide schema compatibility, owners, freshness and source-to-dashboard lineage.
- **Learner deliverable.** Save versioned contracts, quality checks, lineage and a faulty-change incident note under project/governance/.
- **Acceptance evidence.** Optional field preserves existing consumers, incompatible type fails the designated check, and lineage names source columns, transform, owner and downstream consumers.

## Week 24 Privacy and data lifecycle

[Worked lesson](course/19-operations.md#week-24-privacy-retention-and-downstream-deletion) · [Assignment](19-24-reliability-and-governance.md#week-24-privacy-and-data-lifecycle) · [Project example](../project/serving.py) · [Restore and deletion replay](roadmap-coverage.md#week-24-restore-and-deletion-replay) · [Worked and independent projects](projects/week-24.md)

- **Prerequisites.** Weeks 22–23 access and lineage, with the reference activation fixture available locally.
- **Worker scope (high).** Data lifecycle reviewer. Guide inventory, retention, suppression, restore ordering and request audit evidence.
- **Learner deliverable.** Save an inventory, retention matrix, deletion runbook, and opaque request record under project/governance/privacy/.
- **Acceptance evidence.** Repeat a synthetic deletion request with stable outcome. The customer is absent from serving and export after old input replay, and the note records the raw, backup and restore handling.

## Week 25 Business intelligence

[Worked lesson](course/25-serving.md#week-25-analytics-and-business-intelligence) · [Assignment](25-28-serving-and-ml.md#week-25-analytics-and-business-intelligence) · [Project example](../project/integrations/dashboard.py) · [Worked and independent projects](projects/week-25.md)

- **Prerequisites.** Weeks 7–8 tested mart, Week 21 freshness signal, and Week 22 read-only role.
- **Worker scope (medium).** BI reviewer. Guide metric grain, category filters, staleness labels, and independent query checks.
- **Learner deliverable.** Save a dashboard, metric dictionary, and an export or screenshot under project/serving/.
- **Acceptance evidence.** Unfiltered and filtered results match SQL, including 2,500 cents for January 1 Electronics in the reference fixture. Show data date and explain distinct counts across categories.

## Week 26 Reverse ETL

[Worked lesson](course/25-serving.md#week-26-reverse-etl-and-destination-reconciliation) · [Assignment](25-28-serving-and-ml.md#week-26-reverse-etl) · [Project example](../project/serving.py) · [Worked and independent projects](projects/week-26.md)

- **Prerequisites.** Weeks 22–24 field allowlist, contracts and suppression; a local CRM or destination fixture.
- **Worker scope (high).** Activation reviewer. Check ID mapping, partial failure, retry convergence and ineligibility handling.
- **Learner deliverable.** Save the local export job, mapping, fixtures and reconciliation under project/activation/.
- **Acceptance evidence.** Partial failure and duplicate retry converge to the same key set as the source segment. Suppressed IDs and restricted fields are absent, and checkpoints reflect successful destination writes.

## Week 27 Point-in-time ML data

[Worked lesson](course/25-serving.md#week-27-features-labels-and-point-in-time-data) · [Assignment](25-28-serving-and-ml.md#week-27-machine-learning-data-preparation) · [Project example](../project/ml.py) · [Worked and independent projects](projects/week-27.md)

- **Prerequisites.** Weeks 7 and 23 stable keys, grain and timestamp rules, with the synthetic purchase dataset.
- **Worker scope (high).** ML data reviewer. Guide event and availability bounds, temporal splits, leakage tests and baseline evaluation.
- **Learner deliverable.** Save feature SQL, split manifest and baseline metrics under project/ml/.
- **Acceptance evidence.** Same seed and dataset reproduce the splits. The portable fixture yields 144 train, 80 validation, and 128 test examples. Label horizons stay within boundaries and a future feature fails validation. Record baseline and constant-probability accuracy and Brier score.

## Week 28 Model tracking and scoring

[Worked lesson](course/25-serving.md#week-28-model-tracking-scoring-and-drift) · [Assignment](25-28-serving-and-ml.md#week-28-mlops-handoff) · [Project example](../project/integrations/mlflow_lab.py) · [Worked and independent projects](projects/week-28.md)

- **Prerequisites.** Week 27 versioned training dataset, feature schema and baseline. Use local MLflow or a run manifest.
- **Worker scope (high).** MLOps reviewer. Guide version pinning, schema checks, drift and restoring a prior model.
- **Learner deliverable.** Save scoring code, feature schema, traceable run records and rollback evidence under project/ml/.
- **Acceptance evidence.** Reconstruct a score by dataset, code and model IDs. Invalid input fails before scoring, a shifted fixture flags drift, and the previous model reproduces its saved scores.

## Week 29 Capstone batch integration

[Worked lesson](course/29-capstone.md#week-29-backfill-and-publish-the-batch-path) · [Assignment](capstone.md#week-29-define-the-demo-and-finish-the-batch-path) · [Project example](../project/batch.py) · [Worked and independent projects](projects/week-29.md)

- **Prerequisites.** Weeks 5–8 and 13 extract, raw checksums, mart and DAG evidence, plus Week 12 workload design.
- **Worker scope (high).** Batch integration reviewer. Guide the portable reference and PostgreSQL, dbt, and Airflow profile using the same fixture dates.
- **Learner deliverable.** Save architecture, run profiles, source contract, run IDs and reconciliation in the capstone evidence.
- **Acceptance evidence.** January 1 and 2 show 3,000 and 3,250 cents and one and two completed orders. Two-date backfill and one-date rerun preserve totals and unique keys against independent SQL.

## Week 30 Capstone stream and serving integration

[Worked lesson](course/29-capstone.md#week-30-replay-the-stream-and-serve-a-result) · [Assignment](capstone.md#week-30-integrate-streaming-and-serving) · [Project example](../project/stream.py) · [Worked and independent projects](projects/week-30.md)

- **Prerequisites.** Week 29 dated sales mart, Weeks 16–17 broker/replay evidence, and Week 25 dashboard.
- **Worker scope (high).** Streaming integration reviewer. Guide restart, window policy, traceability and mart/dashboard verification.
- **Learner deliverable.** Save offset reports, independent window reference, policy and sales report export, with file and Kafka results labeled by runtime.
- **Acceptance evidence.** Portable fixture accounts for 5 accepted, 1 duplicate, 1 invalid and 1 late. Finalized counts are 2, 1 and 1. Compare broker-backed results against their accepted input and independently verify one dashboard filter.

## Week 31 Capstone recovery and governance

[Worked lesson](course/29-capstone.md#week-31-recover-failed-runs-and-verify-access) · [Assignment](capstone.md#week-31-test-recovery-and-operations) · [Project example](../project/operations.py) · [Worked and independent projects](projects/week-31.md)

- **Prerequisites.** Weeks 29–30 integrated paths and Weeks 19–24 CI, runbook, access, lineage and retention evidence.
- **Worker scope (high).** Incident exercise reviewer. Guide fault injection, targeted recovery, freshness and access verification.
- **Learner deliverable.** Run the [flash-sale workload](capstone.md#run-the-flash-sale-workload), save its acceptance.json, and include one batch and one stream incident report, CI/test output, role checks and source-to-metric lineage with retention policy.
- **Acceptance evidence.** Failed publish leaves prior totals intact, interrupted stream resumes at the expected boundary, and stale health recovers. Verify permitted and denied reads and capture the affected run ID, partition and offsets.

## Week 32 Capstone reproduction and walkthrough

[Worked lesson](course/29-capstone.md#week-32-reproduce-and-present-the-project) · [Assignment](capstone.md#week-32-reproduce-and-present-the-project) · [Project example](../project/README.md) · [Worked and independent projects](projects/week-32.md)

- **Prerequisites.** Weeks 29–31 evidence and committed lab code, plus Week 12 cost assumptions. Add Weeks 26–28 evidence for any activation or ML extension.
- **Worker scope (high).** Release reviewer. Guide clean-checkout reproduction and evidence review across documented runtime profiles.
- **Learner deliverable.** Produce setup and shutdown instructions, architecture, expected results, known limitations and a five-minute walkthrough in the portfolio.
- **Acceptance evidence.** A clean checkout runs tests, executes the demo twice with stable totals and windows, renders the dashboard, and follows the service profiles and shutdown steps. Walkthrough traces an order and event and presents one recovery and one measured or assumption-backed scale/cost decision.
