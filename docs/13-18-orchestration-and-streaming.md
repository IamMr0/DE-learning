# Weeks 13 to 18 Orchestration and Streaming

[Worked lessons and code](course/13-processing.md) · [Learning plan](learning-plan.md) · [Weeks 7 to 12](07-12-storage-and-modeling.md) · [Weeks 19 to 24](19-24-reliability-and-governance.md)

Schedule the existing batch pipeline, run one distributed transform, and process Kafka click events with an explicit policy for duplicates, replay, and late data. Use local execution profiles to run the heavier components one at a time if needed.

## Week 13 Workflow orchestration with Airflow

**Learn.** Study DAGs, dependencies, scheduling, logical dates and data intervals, retries, timeouts, concurrency, executors, catchup, backfills, and task idempotency. Compare Airflow, Prefect, and Luigi for workflow orchestration. Explain how dbt handles transformation dependencies and testing within an orchestrated workflow.

**Build.**

1. Wire extract, validation, load, dbt, and reconciliation into an Airflow DAG. Pass paths or identifiers between tasks and keep bulk data in storage.
2. Backfill two dates, rerun one date, and inject a database failure. Use only a test database for the failure exercise. Measure how task retry interacts with the batch load's commit boundary.

**Save.** Put the DAG and local setup instructions in `project/orchestration/` with task logs or a documented run.

**Check.** Backfill totals match independent SQL, one date can be replayed safely, and a failed upstream task blocks publication.

## Week 14 Distributed systems and Hadoop

**Learn.** Study cluster roles, network partitions, replication, sharding, consistency, leader election, failure detection, scheduling, and resource allocation. Trace HDFS blocks through NameNode metadata and DataNode storage. Trace mapper, shuffle, and reducer stages in MapReduce. Explain how YARN allocates resources and compare it with Kubernetes scheduling. Relate data locality and retries to storage and network costs.

**Build.**

1. Run a two-stage map and reduce simulation on retail logs. Draw the equivalent HDFS and YARN execution path. A local Hadoop lab is optional.
2. Split input by a balanced key, then repeat with one popular key. Measure per-partition counts and explain retry behavior if a worker stops after writing partial output.

**Save.** Put the simulation and cluster diagrams under `project/distributed/`.

**Check.** Totals reconcile after retry. You can locate the shuffle, identify the slow partition, and explain which cluster component acts on each failure.

## Week 15 Distributed batch with PySpark

**Learn.** Use the Spark driver, executors, lazy DataFrame operations, partitions, narrow and wide transformations, shuffles, query plans, join strategies, skew, caching, and output partitioning. Relate local execution to a cluster. Review serializing records and checkpointing where relevant.

**Build.**

1. Read Parquet, join click events to products, and compute event counts and sessions or daily aggregates. Use seeded input that includes a skewed product. Compare with DuckDB or SQL on the same fixture.
2. Compare two execution plans, such as a standard join and a valid broadcast join. Record timing at two input sizes and inspect output file counts.
3. Complete the week 10 table-format snapshot exercise if you deferred it.

**Save.** Put the Spark job, a small fixture generator, and benchmark instructions in `project/spark/`.

**Check.** Reference and Spark aggregates match. You can identify shuffle boundaries and explain when your tuning helps and when it consumes too much memory.

## Week 16 Messaging and Kafka

**Learn.** Compare synchronous calls, asynchronous queues, publish and subscribe, and retained logs. Study Kafka topics, partitions, keys, offsets, consumer groups, retention, replay, and ordering within a partition. Compare RabbitMQ routing, SQS queues, and SNS fan-out. Learn message schemas, acknowledgments, retry limits, dead-letter handling, and delivery semantics.

**Build.**

1. Publish a fixed set of click events to Kafka with a documented partition key and stable event IDs. Consume them with two different consumer groups and inspect partition assignments.
2. Replay the fixture with a new group. Inject a malformed payload and simulate a consumer stop between committing the sink and committing the offset. Handle duplicates in the sink.

**Save.** Put producer, consumer, event schema, and failure notes in `project/streaming/`.

**Check.** Both groups can read the expected input. Restart and replay converge to one sink record per valid event ID and route malformed payloads to the configured destination.

## Week 17 Stream processing and change data capture

**Learn.** Compare batch, microbatch, hybrid, and continuously processed flows by latency and recovery. Study event time, processing time, windows, watermarks, checkpoints, state, backpressure, and backfill or replay. Define how a deduplication horizon limits guarantees. Learn change data capture (CDC) snapshot plus log offset, ordering, deletes, and schema changes.

**Build.**

1. Use Spark Structured Streaming or a small local event processor to aggregate Kafka clicks into fixed UTC event-time windows. Document the late-arrival cutoff and where records that miss it are handled. Implement the cutoff explicitly where the chosen engine's behavior requires it.
2. Test on-time, in-window late, beyond-cutoff, and duplicate events. Advance event time when testing a watermark-driven engine so the expected window closes. Restart from a checkpoint and reconcile accepted events against a batch reference.
3. Simulate a source snapshot followed by insert, update, and delete events. Document how you would preserve the snapshot and log boundary with a log-based CDC connector.

**Save.** Add the streaming job, replay fixture, and CDC notes to `project/streaming/`.

**Check.** Finalized fixture windows match the documented cutoff and reference result. Restart and replay preserve expected output for the promised deduplication horizon.

## Week 18 Docker and Kubernetes

**Learn.** Review images, registries, volumes, networks, and Compose. Study Kubernetes Pods, Jobs, CronJobs, Deployments, Services, resource requests and limits, probes, ConfigMaps, Secrets, access controls, and rollout behavior. Compare self-hosted Kubernetes, Google Kubernetes Engine, and Amazon EKS.

**Build.**

1. Build a versioned image for a batch job. Run it as a Compose service, then as a one-shot Kubernetes Job on a local cluster such as kind. Supply configuration via the environment or a mounted config.
2. Force the Job to fail by changing a required setting. Inspect its events and logs, repair the setting, and rerun. Define what a health probe would measure for a long-lived service.

**Save.** Put the Dockerfile, Compose configuration, and example Job manifest under `project/deploy/`.

**Check.** Both run modes yield the same fixture totals. You can diagnose a configuration failure using logs and distinguish a failed Job from a failed deployment readiness check.

## Reading

- Orchestration. [Apache Airflow](https://airflow.apache.org/docs/) · [Prefect](https://www.prefect.io/docs/v3/get-started) · [Luigi](https://luigi.readthedocs.io/)
- Distributed processing and messaging. [Apache Hadoop](https://hadoop.apache.org/docs/) · [Apache Spark](https://spark.apache.org/docs/latest/) · [Apache Kafka](https://kafka.apache.org/documentation/) · [Debezium](https://debezium.io/documentation/)
- Containers and scheduling. [Docker](https://docs.docker.com/) · [Kubernetes](https://kubernetes.io/docs/)
