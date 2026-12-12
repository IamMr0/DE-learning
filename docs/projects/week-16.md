# Study week 7 · Lab 16 · Kafka messaging and offsets

Complete the [Week 7 production exercise](../production-exercises.md#week-7) and its [roadmap assignments](../roadmap-by-week.md) alongside this project pair.

[Course lesson](../course/13-processing.md#week-16-messaging-and-kafka-offsets)

## Worked project

Run from the repository root.

```text
python -m project.weeks --week 16 --output .lab/studio
```

Read the [Python lab](../../project/weeks/w16.py). A SQLite retained-log simulation supplies the eight retail payloads on one partition, while a separate SQLite sink persists outcomes. The first group reads four messages and stops after writing offset 3 to the sink. The next group offset stays at 3. Resume reads five records including one replay, and the independent audit group reads all eight. The final sink contains five accepted events, one duplicate, one late event and one malformed record at offset 5.

### Deployment check

Set `STUDIO_DATA_DIR` to the absolute path of the published `.lab/studio` directory and start the web process. Request `GET /api/weeks/16` and open `/weeks/16`. Verify that the API returns `week: 16` and that the page shows the same probes and values. [Shared studio startup](README.md#run-the-reference-product)

## Required production drill · Kafka consumer recovery

Use Docker Compose and Python 3.12 or later from the repository root. The [drill driver](../../project/integrations/kafka_recovery.py) uses the Compose broker on `localhost:19092`. Run the drill separately from the portable SQLite walkthrough above.

```sh
docker compose --profile streaming up -d --wait kafka
python -m venv .lab/kafka-venv
.lab/kafka-venv/bin/python -m pip install confluent-kafka==2.16.2
.lab/kafka-venv/bin/python -m project.integrations.kafka_recovery --run-id week7-drill-01
```

In PowerShell, run the same Compose and `venv` commands, then use the Windows Python path. [Kafka Python client release](https://pypi.org/project/confluent-kafka/2.16.2/)

```powershell
.lab/kafka-venv/Scripts/python.exe -m pip install confluent-kafka==2.16.2
.lab/kafka-venv/Scripts/python.exe -m project.integrations.kafka_recovery --run-id week7-drill-01
```

Use a fresh run ID each time, including after an interrupted run. The driver creates `lab16-recovery-week7-drill-01` with exactly two partitions, its `-workers` and `-audit` groups, and fresh SQLite files under `.lab/kafka-recovery/week7-drill-01/`. Save the JSON output beginning with `setup`, which prints the resource names for your run. The driver checks each checkpoint and exits with an error if the evidence differs.

### Expected evidence

1. `before_failure_assignment` shows two active members of the same group, each owning one partition. Both consumers process source offset `0` on their respective partitions. `before_failure_offsets` shows committed next offset `1`, log end `1`, and lag `0` for both partitions.
2. The driver publishes source offset `1` to the failure worker's partition. The worker commits that event to SQLite and exits with code `73` before sending the Kafka offset commit or closing its consumer. `after_failure_offsets` shows the accepted row at source offset `1` in SQLite and the broker's committed next offset still at `1`. The affected partition has log end `2` and lag `1`. The other partition remains at offset `1` with lag `0`.
3. After Kafka detects the missing worker and rebalances, `after_failure_assignment` shows the survivor owning both partitions. `survivor_replay` shows the same partition and offset `1` with decision `replayed`. The driver publishes the remaining records and `after_recovery_offsets` shows committed next offset `4`, log end `4`, and lag `0` on both partitions.
4. `primary_sink` and `audit_sink` each show eight durable source rows, six distinct accepted event IDs, one duplicate at partition `0` offset `3`, one malformed record at partition `1` offset `3`, and six aggregate views. The audit uses a fresh group and its own SQLite file, reads all eight Kafka records from the start, and independently reaches lag `0`. `verified` confirms that both sinks match. The replay of the crashed record leaves the aggregate unchanged. The duplicate is a separate Kafka record with an existing event ID.

`committed_next` is the next offset the group should read. Lag is the broker's log end minus that committed offset. The driver captures membership while the consumers are active. After it exits, you can reproduce the final worker and audit offset checks with Kafka's CLI. Both groups should have no active members.

```sh
docker compose --profile streaming exec -T kafka /opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server kafka:9092 --describe --group lab16-recovery-week7-drill-01-workers
docker compose --profile streaming exec -T kafka /opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server kafka:9092 --describe --group lab16-recovery-week7-drill-01-audit
```

### Verification recorded on December 11, 2026

The drill passed with the Compose service running Apache Kafka 4.1.1 and Python 3.15 on Windows. The failed worker initially held partition `0`. Its SQLite row at offset `1` survived exit code `73`, while Kafka still showed committed next offset `1` and lag `1`. The survivor took both partitions and replayed `0:1`. Kafka's CLI confirmed offset `4` and lag `0` on both partitions for both groups. Each SQLite sink contained eight source rows and six aggregate views. The portable walkthrough also published its week 16 report.

### Cleanup

After saving your evidence, delete only this run's groups and topic. Substitute the names from `setup` if you used another run ID. Keep its local sink directory for review or delete that specific directory. If you started Kafka just for the drill, stop it with `docker compose --profile streaming stop kafka`.

```sh
docker compose --profile streaming exec -T kafka /opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server kafka:9092 --delete --group lab16-recovery-week7-drill-01-workers --group lab16-recovery-week7-drill-01-audit
docker compose --profile streaming exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:9092 --delete --topic lab16-recovery-week7-drill-01
```

## Independent project · Repair dispatch event log

A field service desk needs to track jobs without double-counting one when a consumer restarts. Write eight local JSONL messages containing six distinct `event_id` values, one repeat of a valid event ID, and one malformed record. Give the valid records `job_id,technician_id,status,emitted_at` and use `job_id` as the Kafka key. Include two status changes for the same job.

Use Kafka or a local retained-log simulation for the first pass. Persist consumer group progress and durable handling in SQLite. Store malformed records with source topic, partition and offset. Commit progress only after the database transaction. Expose `GET /api/dispatch-events` and a page with counts, last committed offsets, and failure location.

### Acceptance and operations

- Run a consumer to completion and verify six distinct accepted IDs, one duplicate and one malformed record. Have a second group read the same eight messages from the start.
- Stop the first consumer after sink commit and before progress commit. It must report replay on startup, advance progress past the interrupted record and leave the six accepted IDs unchanged.
- Give staging its own topic and consumer groups. Record partition assignments for two consumers if using Kafka. Verify that restarting the read-only API does not affect progress and document how to inspect a malformed message without republishing it.

Plan about nine hours. Spend one hour on fixtures and design, three on the pipeline and persistence, two on serving and UI, two on failure and deployment checks, and one on the runbook. Reuse the studio shell, table components and SQLite helpers where they fit.
