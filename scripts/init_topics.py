"""
Kafka Topic Initialization Script.

Creates all required Kafka topics for the fraud detection system.
Safe to run multiple times — uses AdminClient with error handling for
TOPIC_ALREADY_EXISTS.

Exit codes:
  0 — success
  1 — failure (broker unreachable or unexpected error)
"""

import logging
import sys

from confluent_kafka.admin import AdminClient, NewTopic
from confluent_kafka import KafkaException

from config import KAFKA_BOOTSTRAP_SERVERS, KAFKA_TOPICS

logger = logging.getLogger("init_topics")

TOPIC_CONFIG: list[dict] = [
    {"name": KAFKA_TOPICS["tx_stream"],     "partitions": 3, "replication": 1},
    {"name": KAFKA_TOPICS["fraud_alerts"],  "partitions": 1, "replication": 1},
    {"name": KAFKA_TOPICS["decisions"],     "partitions": 1, "replication": 1},
]


def run() -> None:
    logger.info("Connecting to Kafka at %s", KAFKA_BOOTSTRAP_SERVERS)
    admin = AdminClient({"bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS})

    new_topics = [
        NewTopic(
            t["name"],
            num_partitions=t["partitions"],
            replication_factor=t["replication"],
        )
        for t in TOPIC_CONFIG
    ]

    futures = admin.create_topics(new_topics)

    success = True
    for topic, future in futures.items():
        try:
            future.result()
            logger.info("Topic created: %s", topic)
        except KafkaException as exc:
            # Error code 36 = TOPIC_ALREADY_EXISTS — not a failure condition
            if "TOPIC_ALREADY_EXISTS" in str(exc):
                logger.info("Topic already exists (skipping): %s", topic)
            else:
                logger.error("Failed to create topic %s: %s", topic, exc)
                success = False

    if not success:
        sys.exit(1)

    logger.info(
        "Kafka topic initialization complete. Topics: %s",
        [t["name"] for t in TOPIC_CONFIG],
    )


if __name__ == "__main__":
    run()
