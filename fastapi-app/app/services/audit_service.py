"""
Background task feature (requirement 9), FastAPI version.

Unlike Flask, FastAPI has a built-in BackgroundTasks primitive: the route function
accepts a `background_tasks: BackgroundTasks` param and calls
`background_tasks.add_task(func, ...)`. FastAPI guarantees the task runs AFTER the
HTTP response has been sent, with no extra infrastructure (thread pool, Celery,
etc.) required for this simple case. This is one of the clearest ergonomic wins
FastAPI has over Flask for this specific requirement.
"""
import json
import logging
import os
from datetime import datetime, timezone

logger = logging.getLogger("app.audit")

_AUDIT_LOG_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "logs", "audit.log"
)


def write_audit_entry(action: str, entity_type: str, entity_id: int, actor_id: int = None, details: dict = None):
    os.makedirs(os.path.dirname(_AUDIT_LOG_PATH), exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "action": action,
        "entity_type": entity_type,
        "entity_id": entity_id,
        "actor_id": actor_id,
        "details": details or {},
    }
    with open(_AUDIT_LOG_PATH, "a") as f:
        f.write(json.dumps(entry) + "\n")
    logger.info("Audit entry written: %s %s#%s", action, entity_type, entity_id)
