from sqlalchemy.orm import Session
from app.models import Task, Project, User, Tag
from app.utils.errors import NotFoundError


def _resolve_tags(db: Session, tag_names):
    tags = []
    for name in tag_names or []:
        tag = db.query(Tag).filter_by(name=name).first()
        if not tag:
            tag = Tag(name=name)
            db.add(tag)
        tags.append(tag)
    return tags


def create_task(db: Session, data) -> Task:
    if not db.query(Project).get(data.project_id):
        raise NotFoundError(f"Project {data.project_id} not found")
    if data.assignee_id and not db.query(User).get(data.assignee_id):
        raise NotFoundError(f"Assignee user {data.assignee_id} not found")

    task = Task(
        title=data.title,
        description=data.description,
        project_id=data.project_id,
        assignee_id=data.assignee_id,
        status=data.status,
        priority=data.priority,
        due_date=data.due_date,
        tags=_resolve_tags(db, data.tags),
    )
    try:
        db.add(task)
        db.commit()
        db.refresh(task)
    except Exception:
        db.rollback()
        raise
    return task


def get_task(db: Session, task_id: int) -> Task:
    task = db.query(Task).get(task_id)
    if not task:
        raise NotFoundError(f"Task {task_id} not found")
    return task


def list_tasks_query(db: Session, project_id=None, status=None, priority=None, assignee_id=None, search=None):
    query = db.query(Task)
    if project_id:
        query = query.filter(Task.project_id == project_id)
    if status:
        query = query.filter(Task.status == status)
    if priority:
        query = query.filter(Task.priority == priority)
    if assignee_id:
        query = query.filter(Task.assignee_id == assignee_id)
    if search:
        query = query.filter(Task.title.ilike(f"%{search}%"))
    return query.order_by(Task.id.desc())


def update_task(db: Session, task_id: int, data) -> Task:
    task = get_task(db, task_id)
    update_fields = data.model_dump(exclude_unset=True, exclude={"tags"})
    for field, value in update_fields.items():
        setattr(task, field, value)
    if data.tags is not None:
        task.tags = _resolve_tags(db, data.tags)
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task_id: int):
    task = get_task(db, task_id)
    db.delete(task)
    db.commit()
