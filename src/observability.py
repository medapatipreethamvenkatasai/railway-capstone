# src/observability.py
import os
import json
from datetime import datetime
from loguru import logger

# Compute project root reliably (src/ -> project root)
HERE = os.path.dirname(os.path.abspath(__file__))       # .../railway-capstone/src
PROJECT_ROOT = os.path.dirname(HERE)                    # .../railway-capstone

LOG_FILE = os.path.join(PROJECT_ROOT, "data", "agent_logs.log")
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

# Add logger to write to project data/agent_logs.log
logger.remove()  # remove default handler
logger.add(LOG_FILE, rotation="5 MB", enqueue=True)

def log_event(trace_id, agent, event, details=None):
    entry = {
        "ts": datetime.utcnow().isoformat() + "Z",
        "trace_id": trace_id,
        "agent": agent,
        "event": event,
        "details": details or {}
    }
    # write JSON line
    logger.info(json.dumps(entry))
