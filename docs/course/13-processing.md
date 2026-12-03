# Weeks 13 to 18 Orchestration Distributed Processing and Streaming

[Course home](../../project/README.md) · [Weeks 7 to 12](07-storage.md) · [Weeks 19 to 24](19-operations.md)

## Week 13 Scheduling retries and backfills

A directed acyclic graph records task dependencies. Airflow associates scheduled work with a data interval. The time the scheduler starts a task can be hours or days after the data interval it should process. Retry a task with the same interval and a bounded policy. Catchup schedules missed intervals according to DAG settings, while an explicit backfill processes selected historical intervals. Concurrency limits protect shared sources and sinks.

Run the pipeline without a scheduler first.

```text
python -m project --work .lab/orchestration catalog
python -m project --work .lab/orchestration extract 2025-01-02
python -m project --work .lab/orchestration publish 2025-01-02
python -m project --work .lab/orchestration reconcile 2025-01-02
```

Use a separate Python 3.12 environment on Linux or WSL for the [Airflow 3 DAG](../../project/orchestration/retail_daily.py). The following starts from the repo root in Bash.

```bash
python -m venv .venv-airflow
source .venv-airflow/bin/activate
python -m pip install "apache-airflow==3.1.5" --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-3.1.5/constraints-3.12.txt"
export AIRFLOW_HOME="$PWD/.lab/airflow"
export AIRFLOW__CORE__DAGS_FOLDER="$PWD/project/orchestration"
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export DE_LAB_DIR="$PWD/.lab/airflow-data"
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
airflow db migrate
airflow dags test retail_daily 2025-01-01
airflow dags test retail_daily 2025-01-02
python -m project --work "$DE_LAB_DIR" sales
```

Expect 3,000 and 3,250 cents. The local DAG passes a date through task metadata and reads payloads from storage. With remote workers, give them a shared object store or durable intermediate table. The Airflow task's result does not carry the full raw dataset. Prefect provides Python flows and tasks. Luigi models dependencies with tasks and targets. dbt determines model order inside a transformation job. These tools solve overlapping parts of the workflow at different levels. [Airflow install instructions](https://airflow.apache.org/docs/apache-airflow/3.1.5/installation/installing-from-pypi.html) · [Airflow TaskFlow](https://airflow.apache.org/docs/apache-airflow/stable/tutorial/taskflow.html)

**Practice.** Run a logical date twice. Force the load task to raise before commit in a private exercise copy and observe that reconciliation cannot run downstream. Remove the fault, rerun the interval, and compare to the standalone query. Explain what would change with multiple Airflow workers.

## Week 14 Clusters Hadoop and MapReduce

Clusters divide work among machines. A coordinator assigns work and workers execute it. Replication provides copies for recovery, while sharding splits ownership. A leader may coordinate writes, and elections reestablish that role after loss. Timeouts and heartbeats detect suspected failure, so retries must account for the possibility that the original worker finished.

In HDFS, the NameNode manages file and block metadata and DataNodes store blocks. YARN schedules resource containers and supervises applications. A MapReduce mapper emits pairs, a shuffle partitions and sorts keys, and a reducer combines each key's records. Data locality can avoid network reads, but the shuffle may still send data across nodes. Kubernetes schedules containers and offers different runtime primitives from YARN.

```text
python -m project map-reduce
```

Expect P1 to have eight records and P2, P3, and P4 one each. The partition holding P1 has at least eight of the eleven records. The local [simulation](../../project/distributed.py) pre-aggregates inside each mapper. The [Hadoop Streaming script](../../project/integrations/hadoop_streaming.py) makes the sorted input contract explicit.

```powershell
'P1','P2','P1' | python -m project.integrations.hadoop_streaming map | Sort-Object | python -m project.integrations.hadoop_streaming reduce
```

```bash
printf 'P1\nP2\nP1\n' | python -m project.integrations.hadoop_streaming map | sort | python -m project.integrations.hadoop_streaming reduce
```

Expect P1 count two and P2 count one. On a Hadoop lab cluster, use the script with the Hadoop Streaming JAR, pass it with `-files`, and specify `python3 hadoop_streaming.py map` and `python3 hadoop_streaming.py reduce`. In the cluster, the framework provides the sort and shuffle between stages.

**Practice.** Compare balanced keys with a hot key and trace one failed map task. Explain why publishing reducer results under a deterministic commit protocol matters when speculative execution runs a task twice.

## Week 15 Spark execution plans

Spark builds a logical plan from lazy transformations and runs it when an action needs a result. The driver plans the job. Executors run tasks over partitions. A projection can run within a partition, while grouping and many joins require a shuffle. Broadcast joins send a small input to workers and can avoid a shuffle of the fact table. Broadcasting a large relation consumes memory on every executor.

Use Linux or WSL with Java 17 or newer and Python 3.12.

```bash
python -m pip install "pyspark>=4.0,<5"
python -m project.integrations.spark_batch --repeat 1000
python -m project.integrations.spark_batch --repeat 10000
```

The [PySpark example](../../project/integrations/spark_batch.py) compares a join with automatic broadcast disabled to an explicitly broadcast lookup. At 1,000 repeats, expect 13,000 electronics rows and 3,000 stationery rows. Both plans agree with the Python reference. Inspect `Exchange`, `SortMergeJoin`, and `BroadcastHashJoin` in the plans. The adaptive optimizer may rewrite some stages. [PySpark installation](https://spark.apache.org/docs/latest/api/python/getting_started/install.html)

**Practice.** Increase the frequency of P1 and inspect stage sizes. Compare `repartition` with `coalesce` when writing output. Explain why caching helps repeated actions only when the cached data fits and stays useful.

## Week 16 Messaging and Kafka offsets

Synchronous communication waits for a response. Asynchronous communication decouples producers and consumers. A queue delivers work to consumers and generally deletes or acknowledges processed messages. A retained log lets multiple consumer groups read independent positions and replay data within retention. Publish/subscribe fans one publication out to multiple subscribers.

Kafka stores ordered offsets per partition. A key influences partition choice. A group distributes partitions among its members. Acknowledging only after a durable write avoids losing a record on a sink failure, but a crash between the database commit and the broker commit can deliver the same offset again. Use a stable event ID and sink idempotency. A dead-letter path records malformed input in a way an operator can inspect and replay deliberately.

Start a fresh local topic with one partition for predictable event order.

```text
docker compose --profile streaming up -d --wait kafka
docker compose exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:9092 --create --topic retail-clicks --partitions 1 --replication-factor 1
python -m pip install confluent-kafka
python -m project.integrations.kafka_lab produce
python -m project.integrations.kafka_lab consume --crash-after 4
python -m project.integrations.kafka_lab consume --limit 5
python -m project.integrations.kafka_lab consume --group retail-review --limit 8
```

The first consume exits after writing offset 3. Resume in the same group, see offset 3 replay, then consume offsets 4 to 7. The separate group sees all eight offsets, and the existing sink reports them as replays. Give new experiments a new topic, group, and path, or reuse the existing topic deliberately. The [client](../../project/integrations/kafka_lab.py) uses a single consumer and a single ordered topic. Keep the original sink state if you reuse a topic and continue from the existing group position. [Kafka quickstart](https://kafka.apache.org/quickstart/) · [Confluent Python client](https://docs.confluent.io/platform/current/clients/confluent-kafka-python/html/index.html)

RabbitMQ routes messages from exchanges to queues. SQS manages a queue and visibility timeout. SNS publishes to subscriptions and can fan notifications out to SQS queues. Compare how each handles acknowledgments, retry limits, retention, and replay. The [messaging comparison](tools.md#messaging-and-orchestration) shows the common producer and consumer contract.

**Practice.** Create a second topic with several partitions and write the partition assignment for two consumers, using the Kafka console tools. Explain why a consumer that assumes global arrival order across multiple partitions would produce unstable event-time outcomes.

## Week 17 Event time windows and CDC

Event time tells when the action happened. Processing time tells when the job saw it. A fixed window assigns observations to a time interval. A watermark bounds how long the lab waits for delayed events and which windows it considers finalized. State stores counts and already-accepted IDs. Checkpoints make restart recoverable. Backpressure slows ingestion when downstream work cannot keep up.

```text
python -m project --work .lab/window stream --stop-after 4
python -m project --work .lab/window stream
python -m project --work .lab/window stream
python -m project --work .lab/window-failure stream --fail-offset 4
python -m project --work .lab/window-failure stream
python -m project cdc
```

The [stream processor](../../project/stream.py) uses ten-minute UTC windows and an allowed lateness of five minutes relative to the largest accepted event time. At 10:07, the cutoff is 10:02. Event e3 at 10:04 is accepted, while e4 at 10:00 is late. The previously accepted ID e1 is a duplicate. One line is invalid. Expect five accepted unique views and a final replay with eight already-recorded offsets. At the end the 10:00 and 10:10 windows are finalized, while 10:20 is open. The audit table lets an independent SQL aggregation verify the windows. The failure command aborts at offset 4 before committing, so the next execution resumes it.

The lab retains deduplication state for the entire teaching stream. An operational system needs a retention policy, a defined replay horizon, and a decision about late events. Compare scheduled batch, microbatch, continuous streaming, and hybrid backfill with the same availability and latency targets. Hybrid designs often use streaming for recent results and batch for corrections.

Change data capture starts with a consistent snapshot and then applies mutations after a log position. The local example starts at offset 10, adds P2 at 11, and removes P1 at 12. P2 remains and the final offset is 12. Treat source log positions as connector-specific. The local example assumes contiguous offsets and a fixed schema. A real connector needs a plan for schema changes, snapshot consistency, and tombstones.

**Practice.** Add a sequence where a record arrives exactly on the cutoff and a duplicate arrives much later. Change the lateness budget and compare finalized windows. Sketch how a new CDC consumer would initialize from a snapshot while the source continues writing.

## Week 18 Containers and cluster orchestration

A Docker image packages the runtime. A registry stores images. Kubernetes runs a container in a Pod and gives it resources, network identity, and configuration. A Job finishes work, a CronJob schedules Jobs, a Deployment updates long-running replicas, and a Service provides a stable endpoint. ConfigMaps hold ordinary configuration. Secrets need scoped access and production secret management. Readiness controls traffic routing, liveness triggers restarts, and resource requests inform scheduling.

```text
docker build -t de-learning:local .
docker compose --profile batch run --rm demo
kind create cluster --name de-learning
kind load docker-image de-learning:local --name de-learning
kubectl --context kind-de-learning apply -f project/deploy/job.yml
kubectl --context kind-de-learning wait --for=condition=complete job/de-learning-demo --timeout=120s
kubectl --context kind-de-learning logs job/de-learning-demo
```

The [Job](../../project/deploy/job.yml) runs the same Python command as the Compose demo. Its output is logged and its scratch volume lives with the Pod. For a durable deployment, configure persistent output and choose a restart and publication model. Create a separate failing lab Job with the following command and inspect it before cleaning up.

```text
kubectl --context kind-de-learning create job de-learning-failed --image=de-learning:local -- python -m project --work /tmp/de-learning-failure publish 2025-01-01
kubectl --context kind-de-learning logs job/de-learning-failed
kubectl --context kind-de-learning describe job de-learning-failed
kind delete cluster --name de-learning
```

The failing job has no extraction manifest. Look for that error in the logs. Compare it with a failing readiness probe on an HTTP exporter, where a running process may receive no service traffic. EKS and GKE manage the Kubernetes control plane and integrate with their cloud IAM and networking. You still choose workload images, access, resources, and data persistence.

**Practice.** Explain what changes when two workers try to publish the same partition. Determine which guarantees come from the scheduler, the database transaction, and the run's idempotency.
