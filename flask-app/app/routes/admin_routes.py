import os
import json
from flask import Blueprint
from app.models import User, Project, Task
from app.utils.response import success_response
from app.utils.auth import require_auth
from app.services import user_service

bp = Blueprint("admin", __name__, url_prefix="/api/admin")

_AUDIT_LOG_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "logs", "audit.log"
)


@bp.get("/summary")
@require_auth(role="admin")
def summary():
    data = {
        "total_users": User.query.count(),
        "total_projects": Project.query.count(),
        "total_tasks": Task.query.count(),
        "tasks_by_status": {s: Task.query.filter_by(status=s).count() for s in Task.VALID_STATUSES},
        "tasks_by_priority": {p: Task.query.filter_by(priority=p).count() for p in Task.VALID_PRIORITIES},
    }
    return success_response(data, "Admin summary")


@bp.get("/audit-log")
@require_auth(role="admin")
def audit_log():
    entries = []
    if os.path.exists(_AUDIT_LOG_PATH):
        with open(_AUDIT_LOG_PATH) as f:
            lines = f.readlines()[-50:]
        entries = [json.loads(line) for line in lines if line.strip()]
    entries.reverse()
    return success_response(entries, "Audit log (last 50 entries)")


@bp.get("/users")
@require_auth(role="admin")
def list_all_users():
    users = User.query.order_by(User.id).all()
    return success_response([u.to_dict() for u in users], "All users")


@bp.delete("/users/<int:user_id>")
@require_auth(role="admin")
def delete_user_admin(user_id):
    user_service.delete_user(user_id)
    return success_response(None, "User deleted")
