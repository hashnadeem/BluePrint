"""
Async version of the report generation feature (requirement 7 explicitly asks for
the SAME feature as requirement 6, implemented asynchronously).

Key difference from the sync version: instead of `time.sleep()` (which blocks the
whole thread), we use `asyncio.sleep()` (which yields control back to the event
loop), and every DB read is an awaited query instead of a blocking one.
"""
import asyncio
import logging
import time
from collections import Counter
from datetime import date
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models import Project, Task
from app.utils.errors import NotFoundError

logger = logging.getLogger("app.report.async")


async def generate_project_report_async(db: AsyncSession, project_id: int, simulate_delay: bool = True) -> dict:
    project = await db.get(Project, project_id)
    if not project:
        raise NotFoundError(f"Project {project_id} not found")

    result = await db.execute(
        select(Task).options(selectinload(Task.comments)).where(Task.project_id == project_id)
    )
    tasks = result.scalars().all()

    logger.info("Starting async report generation for project %s", project_id)
    start = time.time()

    status_counter = Counter()
    priority_counter = Counter()
    total_comments = 0
    overdue = 0

    for task in tasks:
        status_counter[task.status] += 1
        priority_counter[task.priority] += 1
        total_comments += len(task.comments)
        if task.due_date and task.due_date < date.today() and task.status != "done":
            overdue += 1
        if simulate_delay:
            # asyncio.sleep yields to the event loop instead of blocking the thread —
            # other requests can be served concurrently while this "waits".
            await asyncio.sleep(0.01)

    elapsed = time.time() - start
    logger.info("Finished async report for project %s in %.3fs", project_id, elapsed)

    return {
        "project_id": project.id,
        "project_name": project.name,
        "total_tasks": len(tasks),
        "tasks_by_status": dict(status_counter),
        "tasks_by_priority": dict(priority_counter),
        "total_comments": total_comments,
        "overdue_tasks": overdue,
        "generation_time_seconds": round(elapsed, 3),
    }
