"""
Background task feature: Audit Log Creation.

Whenever a task is created, updated, or deleted, we write an audit trail entry.
This is dispatched via app.utils.background.run_in_background so it does NOT
block the HTTP response — it runs on a worker thread after the response has
already been prepared to return to the client.
"""
import json
import logging
import os
from datetime import datetime, timezone

logger = logging.getLogger("app.audit")

_AUDIT_LOG_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "logs", "audit.log"
)


def write_audit_entry(action, entity_type, entity_id, actor_id=None, details=None):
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
