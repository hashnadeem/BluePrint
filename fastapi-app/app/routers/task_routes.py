from typing import Optional
from fastapi import APIRouter, Depends, Query, BackgroundTasks
from sqlalchemy.orm import Session
from app.dependencies import get_db
from app.schemas import TaskCreate, TaskUpdate, TaskOut
from app.services import task_service, audit_service
from app.utils.response import success_response
from app.utils.pagination import paginate_query

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.post("")
def create_task(payload: TaskCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    task = task_service.create_task(db, payload)

    # Background task: FastAPI runs this AFTER the response is sent, no extra
    # infrastructure required (unlike Flask's ThreadPoolExecutor workaround).
    background_tasks.add_task(
        audit_service.write_audit_entry,
        action="create", entity_type="task", entity_id=task.id,
        actor_id=task.assignee_id, details={"title": task.title},
    )

    return success_response(TaskOut.from_orm_task(task), "Task created", 201)


@router.get("")
def list_tasks(
    project_id: Optional[int] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    assignee_id: Optional[int] = None,
    search: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Demonstrates filtering + searching + pagination together:
    GET /api/tasks?status=todo&priority=high&search=login&page=1&page_size=10
    """
    query = task_service.list_tasks_query(
        db, project_id=project_id, status=status, priority=priority,
        assignee_id=assignee_id, search=search,
    )
    items, meta = paginate_query(query, page, page_size)
    return success_response([TaskOut.from_orm_task(t) for t in items], "Tasks retrieved", meta=meta)


@router.get("/{task_id}")
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = task_service.get_task(db, task_id)
    return success_response(TaskOut.from_orm_task(task), "Task retrieved")


@router.patch("/{task_id}")
def update_task(task_id: int, payload: TaskUpdate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    task = task_service.update_task(db, task_id, payload)

    background_tasks.add_task(
        audit_service.write_audit_entry,
        action="update", entity_type="task", entity_id=task.id,
        details={"fields": list(payload.model_dump(exclude_unset=True).keys())},
    )

    return success_response(TaskOut.from_orm_task(task), "Task updated")


@router.delete("/{task_id}")
def delete_task(task_id: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    task_service.delete_task(db, task_id)

    background_tasks.add_task(
        audit_service.write_audit_entry,
        action="delete", entity_type="task", entity_id=task_id,
    )

    return success_response(None, "Task deleted")
