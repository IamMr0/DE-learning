"""Send the fixture to Kafka and commit offsets only after the database commit."""

import argparse
import time
from pathlib import Path

from confluent_kafka import Consumer, Producer

from project.events import parse_event
from project.io import FIXTURES, json_text
from project.stream import persist, prepare, summary


def produce(brokers, topic):
    producer = Producer({"bootstrap.servers": brokers, "enable.idempotence": True, "message.timeout.ms": 10000})
    errors = []

    def delivered(error, message):
        if error:
            errors.append(str(error))

    for line in (FIXTURES / "events.jsonl").read_bytes().splitlines():
        try:
            key = parse_event(line)["product_id"].encode("utf-8")
        except ValueError:
            key = b"invalid"
        producer.produce(topic, key=key, value=line, on_delivery=delivered)
        producer.poll(0)
    if producer.flush(12) or errors:
        raise RuntimeError(f"delivery did not complete: {errors}")


def consume(brokers, topic, group, work, limit, crash_after=None):
    prepare(work)
    stream_id = f"kafka:{brokers}:{topic}"
    consumer = Consumer({
        "bootstrap.servers": brokers, "group.id": group,
        "auto.offset.reset": "earliest", "enable.auto.commit": False,
    })
    received = 0
    deadline = time.monotonic() + 25
    try:
        consumer.subscribe([topic])
        while received < limit and time.monotonic() < deadline:
            message = consumer.poll(1)
            if message is None:
                continue
            if message.error():
                raise RuntimeError(str(message.error()))
            if message.partition() != 0:
                raise RuntimeError("this event-time lab requires exactly one partition")
            decision = persist(work, stream_id, message.partition(), message.offset(), message.value())
            received += 1
            print("offset", message.offset(), decision)
            if received == crash_after:
                raise RuntimeError("simulated crash after sink commit and before Kafka offset commit")
            for offset in consumer.commit(message=message, asynchronous=False):
                if offset.error:
                    raise RuntimeError(str(offset.error))
            deadline = time.monotonic() + 25
    finally:
        consumer.close()
    print(json_text({"received": received, **summary(work, stream_id)}))
    if received < limit:
        raise RuntimeError(f"received {received} of {limit} requested messages before the timeout")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["produce", "consume"])
    parser.add_argument("--brokers", default="localhost:19092")
    parser.add_argument("--topic", default="retail-clicks")
    parser.add_argument("--group", default="retail-learning")
    parser.add_argument("--work", type=Path, default=Path(".lab/kafka"))
    parser.add_argument("--limit", type=int, default=8)
    parser.add_argument("--crash-after", type=int)
    args = parser.parse_args()
    if args.action == "produce":
        produce(args.brokers, args.topic)
    else:
        consume(args.brokers, args.topic, args.group, args.work, args.limit, args.crash_after)


if __name__ == "__main__":
    main()
