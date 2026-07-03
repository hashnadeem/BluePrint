"""
Synchronous processing feature (requirement 6), FastAPI version.

Mirrors the Flask implementation exactly: aggregates every task + comment under
a project, with a small simulated per-item cost, executed as a regular `def`
function. When called from a sync FastAPI path operation, FastAPI runs it in an
external threadpool so it doesn't block the event loop — but from the caller's
perspective the HTTP request still blocks until the full result is ready.
"""
import time
import logging
from collections import Counter
from datetime import date
from sqlalchemy.orm import Session
from app.models import Project
from app.utils.errors import NotFoundError

logger = logging.getLogger("app.report")


def generate_project_report(db: Session, project_id: int, simulate_delay: bool = True) -> dict:
    project = db.query(Project).get(project_id)
    if not project:
        raise NotFoundError(f"Project {project_id} not found")

    logger.info("Starting synchronous report generation for project %s", project_id)
    start = time.time()

    status_counter = Counter()
    priority_counter = Counter()
    total_comments = 0
    overdue = 0

    for task in project.tasks:
        status_counter[task.status] += 1
        priority_counter[task.priority] += 1
        total_comments += len(task.comments)
        if task.due_date and task.due_date < date.today() and task.status != "done":
            overdue += 1
        if simulate_delay:
            time.sleep(0.01)

    elapsed = time.time() - start
    logger.info("Finished report for project %s in %.3fs", project_id, elapsed)

    return {
        "project_id": project.id,
        "project_name": project.name,
        "total_tasks": len(project.tasks),
        "tasks_by_status": dict(status_counter),
        "tasks_by_priority": dict(priority_counter),
        "total_comments": total_comments,
        "overdue_tasks": overdue,
        "generation_time_seconds": round(elapsed, 3),
    }
