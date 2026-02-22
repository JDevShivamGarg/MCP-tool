"""
Neo4j Schema Initialization Script.

Creates all uniqueness constraints and indexes required by the fraud detection
graph schema. Safe to run multiple times — all statements use IF NOT EXISTS.

Run this once after Neo4j is healthy, before starting any other service.

Exit codes:
  0 — success
  1 — failure (Neo4j unreachable or constraint creation error)
"""

import logging
import sys

from neo4j import GraphDatabase
from neo4j.exceptions import ServiceUnavailable

from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD

logger = logging.getLogger("schema_init")

# =============================================================================
# Constraint definitions
# Each tuple: (constraint_name, label, property)
# =============================================================================
UNIQUENESS_CONSTRAINTS: list[tuple[str, str, str]] = [
    ("uc_user_id",           "User",            "user_id"),
    ("uc_account_id",        "Account",         "account_id"),
    ("uc_transaction_id",    "Transaction",     "tx_id"),
    ("uc_device_id",         "Device",          "device_id"),
    ("uc_ip_address",        "IPAddress",       "ip"),
    ("uc_phone_number",      "PhoneNumber",     "number"),
    ("uc_physical_address",  "PhysicalAddress", "address_id"),
]

# =============================================================================
# Index definitions for high-cardinality lookup properties
# Each tuple: (index_name, label, property)
# =============================================================================
INDEXES: list[tuple[str, str, str]] = [
    ("idx_account_risk_score", "Account",     "risk_score"),
    ("idx_transaction_amount", "Transaction", "amount"),
    ("idx_transaction_ts",     "Transaction", "created_at"),
    ("idx_account_created_at", "Account",     "created_at"),
]


def create_constraints(session) -> None:
    for name, label, prop in UNIQUENESS_CONSTRAINTS:
        cypher = (
            f"CREATE CONSTRAINT {name} IF NOT EXISTS "
            f"FOR (n:{label}) REQUIRE n.{prop} IS UNIQUE"
        )
        session.run(cypher)
        logger.info("Constraint ensured: %s (%s.%s)", name, label, prop)


def create_indexes(session) -> None:
    for name, label, prop in INDEXES:
        cypher = (
            f"CREATE INDEX {name} IF NOT EXISTS "
            f"FOR (n:{label}) ON (n.{prop})"
        )
        session.run(cypher)
        logger.info("Index ensured: %s (%s.%s)", name, label, prop)


def run() -> None:
    logger.info("Connecting to Neo4j at %s", NEO4J_URI)
    try:
        driver = GraphDatabase.driver(
            NEO4J_URI,
            auth=(NEO4J_USER, NEO4J_PASSWORD),
        )
        driver.verify_connectivity()
        logger.info("Neo4j connection verified.")
    except ServiceUnavailable as exc:
        logger.error("Cannot reach Neo4j: %s", exc)
        sys.exit(1)

    with driver.session() as session:
        logger.info("Creating uniqueness constraints...")
        create_constraints(session)

        logger.info("Creating indexes...")
        create_indexes(session)

    driver.close()
    logger.info(
        "Schema initialization complete. "
        "%d constraints, %d indexes applied.",
        len(UNIQUENESS_CONSTRAINTS),
        len(INDEXES),
    )


if __name__ == "__main__":
    run()
