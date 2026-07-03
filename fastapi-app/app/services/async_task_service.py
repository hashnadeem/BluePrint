"""
Async service layer (requirement 7).

Every DB call here is awaited: db.execute(...) returns a coroutine, and while it's
pending, the event loop is free to handle other requests concurrently — unlike the
sync service layer where db.query(...) blocks the calling thread until it returns.
"""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models import Task, Project, User, Tag
from app.utils.errors import NotFoundError


async def _resolve_tags(db: AsyncSession, tag_names):
    tags = []
    for name in tag_names or []:
        result = await db.execute(select(Tag).where(Tag.name == name))
        tag = result.scalar_one_or_none()
        if not tag:
            tag = Tag(name=name)
            db.add(tag)
        tags.append(tag)
    return tags


async def create_task(db: AsyncSession, data) -> Task:
    project = await db.get(Project, data.project_id)
    if not project:
        raise NotFoundError(f"Project {data.project_id} not found")
    if data.assignee_id:
        assignee = await db.get(User, data.assignee_id)
        if not assignee:
            raise NotFoundError(f"Assignee user {data.assignee_id} not found")

    task = Task(
        title=data.title,
        description=data.description,
        project_id=data.project_id,
        assignee_id=data.assignee_id,
        status=data.status,
        priority=data.priority,
        due_date=data.due_date,
        tags=await _resolve_tags(db, data.tags),
    )
    try:
        db.add(task)
        await db.commit()
        await db.refresh(task, attribute_names=["tags"])
    except Exception:
        await db.rollback()
        raise
    return task


async def get_task(db: AsyncSession, task_id: int) -> Task:
    result = await db.execute(
        select(Task).options(selectinload(Task.tags)).where(Task.id == task_id)
    )
    task = result.scalar_one_or_none()
    if not task:
        raise NotFoundError(f"Task {task_id} not found")
    return task


async def list_tasks(db: AsyncSession, project_id=None, status=None, priority=None,
                      assignee_id=None, search=None, page=1, page_size=10):
    query = select(Task).options(selectinload(Task.tags))
    if project_id:
        query = query.where(Task.project_id == project_id)
    if status:
        query = query.where(Task.status == status)
    if priority:
        query = query.where(Task.priority == priority)
    if assignee_id:
        query = query.where(Task.assignee_id == assignee_id)
    if search:
        query = query.where(Task.title.ilike(f"%{search}%"))

    count_result = await db.execute(query)
    total = len(count_result.scalars().all())

    page = max(1, page)
    page_size = max(1, min(page_size, 100))
    paged_query = query.order_by(Task.id.desc()).limit(page_size).offset((page - 1) * page_size)
    result = await db.execute(paged_query)
    items = result.scalars().all()

    meta = {
        "page": page, "page_size": page_size, "total_items": total,
        "total_pages": (total + page_size - 1) // page_size if page_size else 0,
    }
    return items, meta


async def delete_task(db: AsyncSession, task_id: int):
    task = await get_task(db, task_id)
    await db.delete(task)
    await db.commit()
