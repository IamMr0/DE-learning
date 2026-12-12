"""Run the two-partition Kafka crash and recovery drill against the local Compose broker."""

import argparse
import multiprocessing
import os
import re
import time
from pathlib import Path

from confluent_kafka import (
    Consumer, ConsumerGroupState, ConsumerGroupTopicPartitions, KafkaError, KafkaException,
    Producer, TopicPartition,
)
from confluent_kafka.admin import AdminClient, NewTopic, OffsetSpec

from project.io import database, json_text, query
from project.stream import persist, prepare, summary


PARTITIONS = (("e1", "e2", "e3", "e1"), ("e4", "e5", "e6", None))
CRASH_EXIT = 73
BROKER_CONFIG = {"bootstrap.servers": "localhost:19092", "broker.address.family": "v4"}


def emit(phase, **data):
    print(json_text({"phase": phase, **data}), flush=True)


def expect(name, actual, expected):
    if actual != expected:
        raise RuntimeError(f"{name}: expected {expected!r}, got {actual!r}")


def subscribe(topic, group, client):
    consumer = Consumer({
        **BROKER_CONFIG,
        "group.id": group,
        "client.id": client,
        "group.protocol": "classic",
        "partition.assignment.strategy": "range",
        "session.timeout.ms": 6000,
        "heartbeat.interval.ms": 1000,
        "auto.offset.reset": "earliest",
        "enable.auto.commit": False,
        "enable.auto.offset.store": False,
    })
    consumer.subscribe([topic])
    return consumer


def handle(consumer, work, topic, message, *, crash=False):
    if message is None:
        return None
    if message.error():
        raise KafkaException(message.error())
    partition, offset = message.partition(), message.offset()
    decision = persist(work, topic, partition, offset, message.value())
    if crash and offset == 1:
        emit("crash_after_sink_commit", client="failure-worker", partition=partition,
             offset=offset, decision=decision, exit_code=CRASH_EXIT)
        os._exit(CRASH_EXIT)

    committed, = consumer.commit(message=message, asynchronous=False)
    if committed.error:
        raise KafkaException(committed.error)
    expect("consumer acknowledgement", committed.offset, offset + 1)
    return partition, offset, decision


def failure_worker(topic, group, work):
    consumer = subscribe(topic, group, "failure-worker")
    try:
        deadline = time.monotonic() + 90
        while time.monotonic() < deadline:
            handle(consumer, work, topic, consumer.poll(0.2), crash=True)
        raise RuntimeError("failure worker timed out before receiving its crash record")
    finally:
        consumer.close()


def publish(producer, topic, coordinates):
    delivered = []
    for partition, offset in coordinates:
        event_id = PARTITIONS[partition][offset]
        payload = b"malformed-json"
        if event_id is not None:
            payload = json_text({
                "event_id": event_id,
                "event_time": "2025-01-01T10:00:00Z",
                "ingested_at": "2025-01-01T10:00:01Z",
                "event_type": "view",
                "product_id": f"P{partition}",
                "customer_id": "C1",
            }).encode("utf-8")
        producer.produce(topic, partition=partition, key=f"P{partition}", value=payload,
                         on_delivery=lambda error, msg: delivered.append((error, msg)))
    expect("undelivered messages", producer.flush(15), 0)
    for error, _ in delivered:
        if error:
            raise KafkaException(error)
    expect("producer delivery coordinates",
           sorted((msg.partition(), msg.offset()) for _, msg in delivered), coordinates)


def assignments(admin, group):
    try:
        description = admin.describe_consumer_groups([group], request_timeout=5)[group].result()
    except KafkaException as error:
        if error.args[0].code() in {
            KafkaError.GROUP_ID_NOT_FOUND, KafkaError.NOT_COORDINATOR,
            KafkaError.COORDINATOR_LOAD_IN_PROGRESS, KafkaError.COORDINATOR_NOT_AVAILABLE,
        }:
            return {}
        raise
    if description.state != ConsumerGroupState.STABLE:
        return {}
    return {member.client_id: sorted(part.partition for part in member.assignment.topic_partitions)
            for member in description.members}


def offsets(admin, group, topic):
    partitions = [TopicPartition(topic, part) for part in range(len(PARTITIONS))]
    requested = ConsumerGroupTopicPartitions(group, partitions)
    committed = admin.list_consumer_group_offsets([requested], request_timeout=5)[group].result()
    ends = admin.list_offsets({part: OffsetSpec.latest() for part in partitions}, request_timeout=5)
    rows = []
    for part in sorted(committed.topic_partitions, key=lambda item: item.partition):
        if part.error:
            raise KafkaException(part.error)
        end = ends[TopicPartition(topic, part.partition)].result().offset
        next_offset = part.offset if part.offset >= 0 else None
        rows.append({"partition": part.partition, "committed_next": next_offset,
                     "log_end": end, "lag": end - (next_offset or 0)})
    return rows


def wait_for(description, probe, *, poll=None):
    deadline = time.monotonic() + 45
    while time.monotonic() < deadline:
        if poll is not None:
            poll()
        result = probe()
        if result is not None:
            return result
    raise RuntimeError(f"timed out waiting for {description}")


def read_sink(work, topic):
    with database(work / "retail.db", read_only=True) as connection:
        return query(connection, """
            SELECT source_partition AS partition, source_offset AS offset, decision, event_id
            FROM stream_input WHERE stream = ? ORDER BY source_partition, source_offset
        """, (topic,))


def verify_sink(work, topic, label):
    rows = read_sink(work, topic)
    accepted_ids = sorted(row["event_id"] for row in rows if row["decision"] == "accepted")
    coordinates = [(row["partition"], row["offset"], row["decision"]) for row in rows]
    expect(f"{label} accepted event IDs", accepted_ids, [f"e{n}" for n in range(1, 7)])
    expect(f"{label} source coordinates", coordinates, [
        (0, 0, "accepted"), (0, 1, "accepted"), (0, 2, "accepted"), (0, 3, "duplicate"),
        (1, 0, "accepted"), (1, 1, "accepted"), (1, 2, "accepted"), (1, 3, "invalid"),
    ])
    totals = summary(work, topic)
    views = sum(window["views"] for window in totals["windows"])
    expect(f"{label} aggregate views", views, 6)
    emit(label, path=str(work / "retail.db"), input_rows=len(rows),
         accepted_ids=accepted_ids, counts=totals["counts"], aggregate_views=views)
    return rows


def recover(admin, producer, work, topic, group):
    worker = multiprocessing.get_context("spawn").Process(target=failure_worker, args=(topic, group, work))
    survivor = subscribe(topic, group, "survivor")
    worker.start()
    try:
        def split_assignment():
            members = assignments(admin, group)
            if set(members) == {"failure-worker", "survivor"} and sorted(members.values()) == [[0], [1]]:
                return members
            return None

        split = wait_for("one partition per consumer", split_assignment, poll=lambda: survivor.poll(0.2))
        emit("before_failure_assignment", members=split)
        failed_partition, = split["failure-worker"]

        def checkpoint(next_offset):
            rows = offsets(admin, group, topic)
            if [row["committed_next"] for row in rows] == [next_offset, next_offset]:
                return rows
            return None

        def poll_survivor():
            return handle(survivor, work, topic, survivor.poll(0.2))

        publish(producer, topic, [(0, 0), (1, 0)])
        baseline = wait_for("initial offset commits", lambda: checkpoint(1), poll=poll_survivor)
        expect("lag before failure", [row["lag"] for row in baseline], [0, 0])
        emit("before_failure_offsets", offsets=baseline)

        publish(producer, topic, [(failed_partition, 1)])
        worker.join(25)
        expect("failure worker exit code", worker.exitcode, CRASH_EXIT)
        pending = offsets(admin, group, topic)
        lag = [int(part == failed_partition) for part in range(2)]
        expect("offsets at the crash boundary", pending, [
            {"partition": part, "committed_next": 1, "log_end": 1 + lag[part], "lag": lag[part]}
            for part in range(2)
        ])
        durable = read_sink(work, topic)
        expect("sink rows committed at the crash boundary",
               [(row["partition"], row["offset"], row["decision"]) for row in durable],
               [(part, offset, "accepted") for part in range(2)
                for offset in range(2 if part == failed_partition else 1)])
        emit("after_failure_offsets", offsets=pending, durable_rows=durable)

        pending_messages = []

        def poll_for_reassignment():
            # Poll serves the rebalance callbacks. Defer any delivery until we record the assignment.
            message = survivor.poll(0.2)
            if message is not None:
                pending_messages.append(message)

        def reassigned():
            members = assignments(admin, group)
            return members if members == {"survivor": [0, 1]} else None

        members = wait_for("partition reassignment", reassigned, poll=poll_for_reassignment)
        emit("after_failure_assignment", members=members)
        if pending_messages:
            message, = pending_messages
            replay = handle(survivor, work, topic, message)
        else:
            replay = wait_for("replay delivery", poll_survivor)
        expect("survivor replay", replay, (failed_partition, 1, "replayed"))
        emit("survivor_replay", partition=failed_partition, offset=1, decision="replayed")

        publish(producer, topic, [(part, offset) for part in range(2) for offset in range(1, 4)
                                  if (part, offset) != (failed_partition, 1)])
        deliveries = []

        def drain():
            result = poll_survivor()
            if result is not None:
                deliveries.append(result)

        final = wait_for("recovered offsets", lambda: checkpoint(4), poll=drain)
        expect("new deliveries after replay", len(deliveries), 5)
        expect("additional replays", [row for row in deliveries if row[2] == "replayed"], [])
        expect("recovered group lag", [row["lag"] for row in final], [0, 0])
        emit("after_recovery_offsets", offsets=final)
    finally:
        survivor.close()
        if worker.is_alive():
            worker.terminate()
            worker.join()
        worker.close()


def audit(admin, work, topic, group):
    prepare(work)
    consumer = subscribe(topic, group, "independent-audit")
    deliveries = []
    try:
        deadline = time.monotonic() + 45
        while len(deliveries) < 8 and time.monotonic() < deadline:
            result = handle(consumer, work, topic, consumer.poll(0.2))
            if result is not None:
                deliveries.append(result)
        expect("audit source coordinates", sorted((part, offset) for part, offset, _ in deliveries),
               [(part, offset) for part in range(2) for offset in range(4)])
        expect("audit replays into a fresh sink", [row for row in deliveries if row[2] == "replayed"], [])
        final = offsets(admin, group, topic)
        expect("audit group offsets", final, [
            {"partition": part, "committed_next": 4, "log_end": 4, "lag": 0} for part in range(2)
        ])
        emit("independent_audit_offsets", offsets=final)
    finally:
        consumer.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True, help="fresh suffix for the topic, groups, and sink directory")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,39}", args.run_id):
        parser.error("--run-id must be 1–40 lowercase letters, digits, or hyphens and start with a letter or digit")

    topic = f"lab16-recovery-{args.run_id}"
    group, audit_group = f"{topic}-workers", f"{topic}-audit"
    work = Path(".lab/kafka-recovery") / args.run_id
    work.mkdir(parents=True, exist_ok=False)
    emit("setup", topic=topic, group=group, audit_group=audit_group, work=str(work))
    admin = AdminClient(BROKER_CONFIG)
    admin.create_topics([NewTopic(topic, num_partitions=2, replication_factor=1)], request_timeout=15)[topic].result()
    producer = Producer({**BROKER_CONFIG, "enable.idempotence": True, "message.timeout.ms": 10000})
    primary_work, audit_work = work / "primary", work / "audit"
    prepare(primary_work)

    recover(admin, producer, primary_work, topic, group)
    primary = verify_sink(primary_work, topic, "primary_sink")
    audit(admin, audit_work, topic, audit_group)
    independent = verify_sink(audit_work, topic, "audit_sink")
    expect("primary and audit sink rows", primary, independent)
    emit("verified", matching_rows=len(primary), accepted=6, duplicates=1, malformed=1)


if __name__ == "__main__":
    main()
