"""
Synchronous processing feature: Project Report Generation.

Aggregates every task + comment under a project into a statistics report.
This is deliberately CPU/IO-bound (it iterates every task and every comment,
and simulates per-item processing cost) to represent a genuinely time-consuming
operation, executed synchronously — the HTTP request blocks until it's done and
the full result is returned in the response body.
"""
import time
import logging
from collections import Counter
from app.models import Project
from app.utils.errors import NotFoundError

logger = logging.getLogger("app.report")


def generate_project_report(project_id, simulate_delay=True):
    project = Project.query.get(project_id)
    if not project:
        raise NotFoundError(f"Project {project_id} not found")

    logger.info("Starting synchronous report generation for project %s", project_id)
    start = time.time()

    status_counter = Counter()
    priority_counter = Counter()
    total_comments = 0
    overdue = 0
    from datetime import date

    for task in project.tasks:
        status_counter[task.status] += 1
        priority_counter[task.priority] += 1
        total_comments += len(task.comments)
        if task.due_date and task.due_date < date.today() and task.status != "done":
            overdue += 1
        if simulate_delay:
            # Represents real per-record processing cost (e.g. formatting, scoring)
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
