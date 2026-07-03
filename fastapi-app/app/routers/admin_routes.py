import os
import json
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.dependencies import get_db, require_admin
from app.models import User, Project, Task
from app.services import user_service
from app.utils.response import success_response

router = APIRouter(prefix="/api/admin", tags=["admin"])

_AUDIT_LOG_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "logs", "audit.log"
)


@router.get("/summary")
def summary(db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    data = {
        "total_users": db.query(User).count(),
        "total_projects": db.query(Project).count(),
        "total_tasks": db.query(Task).count(),
        "tasks_by_status": {s: db.query(Task).filter(Task.status == s).count() for s in Task.VALID_STATUSES},
        "tasks_by_priority": {p: db.query(Task).filter(Task.priority == p).count() for p in Task.VALID_PRIORITIES},
    }
    return success_response(data, "Admin summary")


@router.get("/audit-log")
def audit_log(_admin: User = Depends(require_admin)):
    entries = []
    if os.path.exists(_AUDIT_LOG_PATH):
        with open(_AUDIT_LOG_PATH) as f:
            lines = f.readlines()[-50:]
        entries = [json.loads(line) for line in lines if line.strip()]
    entries.reverse()
    return success_response(entries, "Audit log (last 50 entries)")


@router.get("/users")
def list_all_users(db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    users = db.query(User).order_by(User.id).all()
    return success_response([{"id": u.id, "name": u.name, "email": u.email, "role": u.role} for u in users], "All users")


@router.delete("/users/{user_id}")
def delete_user_admin(user_id: int, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    user_service.delete_user(db, user_id)
    return success_response(None, "User deleted")
