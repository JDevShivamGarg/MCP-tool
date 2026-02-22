"""
Central configuration and constants for the Bust-Out Fraud Detection System.

All services import from this module. No credentials, hostnames, or topic names
are to be hardcoded anywhere else in the codebase.
"""

import os
import logging
from typing import Final

# =============================================================================
# Logging
# =============================================================================
LOG_LEVEL: Final[str] = os.environ.get("LOG_LEVEL", "INFO").upper()
logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)

# =============================================================================
# Neo4j
# =============================================================================
NEO4J_URI: Final[str] = os.environ["NEO4J_URI"]
NEO4J_USER: Final[str] = os.environ["NEO4J_USER"]
NEO4J_PASSWORD: Final[str] = os.environ["NEO4J_PASSWORD"]

# =============================================================================
# Kafka
# =============================================================================
KAFKA_BOOTSTRAP_SERVERS: Final[str] = os.environ["KAFKA_BOOTSTRAP_SERVERS"]

# Topic registry — every topic name is defined here exactly once.
KAFKA_TOPICS: Final[dict[str, str]] = {
    "tx_stream": "tx_stream",       # Raw transaction events from load generator
    "fraud_alerts": "fraud_alerts",  # RCA reports from Reviewer Agent
    "decisions": "decisions",        # Audit log of all agent decisions
}

# =============================================================================
# Graph Schema — Node Labels
# =============================================================================
NODE_LABELS: Final[list[str]] = [
    "User",
    "Account",
    "Transaction",
    "Device",
    "IPAddress",
    "PhysicalAddress",
    "PhoneNumber",
]

# =============================================================================
# Graph Schema — Relationship Types
# =============================================================================
RELATIONSHIP_TYPES: Final[list[str]] = [
    "OWNS",
    "MADE",
    "USED_DEVICE",
    "USED_IP",
    "HAS_ADDRESS",
    "HAS_PHONE",
    "SENT_TO",
]

# =============================================================================
# Agent Thresholds
# =============================================================================
FRAUD_THRESHOLD_AMOUNT: Final[float] = float(
    os.environ.get("FRAUD_THRESHOLD_AMOUNT", "5000.00")
)

# =============================================================================
# Ollama (Phase 4)
# =============================================================================
OLLAMA_BASE_URL: Final[str] = os.environ.get(
    "OLLAMA_BASE_URL", "http://host.docker.internal:11434"
)
OLLAMA_MODEL: Final[str] = os.environ.get("OLLAMA_MODEL", "llama3")
