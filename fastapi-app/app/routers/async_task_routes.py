from typing import Optional
from fastapi import APIRouter, Depends, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies import get_async_db
from app.schemas import TaskCreate, TaskOut
from app.services import async_task_service, audit_service
from app.utils.response import success_response

router = APIRouter(prefix="/api/async/tasks", tags=["tasks-async"])


@router.post("")
async def create_task(payload: TaskCreate, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_async_db)):
    task = await async_task_service.create_task(db, payload)

    background_tasks.add_task(
        audit_service.write_audit_entry,
        action="create", entity_type="task", entity_id=task.id,
        actor_id=task.assignee_id, details={"title": task.title, "via": "async"},
    )

    return success_response(TaskOut.from_orm_task(task), "Task created (async)", 201)


@router.get("")
async def list_tasks(
    project_id: Optional[int] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    assignee_id: Optional[int] = None,
    search: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_async_db),
):
    """Async equivalent of GET /api/tasks — filter + search + pagination, all awaited."""
    items, meta = await async_task_service.list_tasks(
        db, project_id=project_id, status=status, priority=priority,
        assignee_id=assignee_id, search=search, page=page, page_size=page_size,
    )
    return success_response([TaskOut.from_orm_task(t) for t in items], "Tasks retrieved (async)", meta=meta)


@router.get("/{task_id}")
async def get_task(task_id: int, db: AsyncSession = Depends(get_async_db)):
    task = await async_task_service.get_task(db, task_id)
    return success_response(TaskOut.from_orm_task(task), "Task retrieved (async)")


@router.delete("/{task_id}")
async def delete_task(task_id: int, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_async_db)):
    await async_task_service.delete_task(db, task_id)
    background_tasks.add_task(
        audit_service.write_audit_entry, action="delete", entity_type="task", entity_id=task_id,
    )
    return success_response(None, "Task deleted (async)")
