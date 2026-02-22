#!/bin/sh
# Entrypoint for the schema_init one-shot container.
# Runs Neo4j schema init first, then Kafka topic creation.
set -e

echo "[entrypoint] Running Neo4j schema initialization..."
python init_schema.py

echo "[entrypoint] Running Kafka topic initialization..."
python init_topics.py

echo "[entrypoint] Initialization complete."
