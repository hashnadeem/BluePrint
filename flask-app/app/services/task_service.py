from app.database.db import db
from app.models import Task, Project, User, Tag
from app.utils.errors import NotFoundError, ValidationError


def _resolve_tags(tag_names):
    tags = []
    for name in tag_names or []:
        tag = Tag.query.filter_by(name=name).first()
        if not tag:
            tag = Tag(name=name)
            db.session.add(tag)
        tags.append(tag)
    return tags


def create_task(data):
    if not Project.query.get(data["project_id"]):
        raise NotFoundError(f"Project {data['project_id']} not found")
    if data.get("assignee_id") and not User.query.get(data["assignee_id"]):
        raise NotFoundError(f"Assignee user {data['assignee_id']} not found")

    task = Task(
        title=data["title"],
        description=data.get("description"),
        project_id=data["project_id"],
        assignee_id=data.get("assignee_id"),
        status=data.get("status", "todo"),
        priority=data.get("priority", "medium"),
        due_date=data.get("due_date"),
        tags=_resolve_tags(data.get("tags")),
    )
    # Single transaction: task + tag creation committed together, rolled back on failure
    try:
        db.session.add(task)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return task


def get_task(task_id):
    task = Task.query.get(task_id)
    if not task:
        raise NotFoundError(f"Task {task_id} not found")
    return task


def list_tasks_query(filters):
    """Builds a filtered/searchable query. Used by the endpoint that demonstrates
    filtering + searching + pagination together (GET /tasks)."""
    query = Task.query
    if filters.get("project_id"):
        query = query.filter(Task.project_id == filters["project_id"])
    if filters.get("status"):
        query = query.filter(Task.status == filters["status"])
    if filters.get("priority"):
        query = query.filter(Task.priority == filters["priority"])
    if filters.get("assignee_id"):
        query = query.filter(Task.assignee_id == filters["assignee_id"])
    if filters.get("search"):
        term = f"%{filters['search']}%"
        query = query.filter(Task.title.ilike(term))
    return query.order_by(Task.id.desc())


def update_task(task_id, data):
    task = get_task(task_id)
    if "status" in data and data["status"] not in Task.VALID_STATUSES:
        raise ValidationError("Invalid status value")
    for field in ("title", "description", "assignee_id", "status", "priority", "due_date"):
        if field in data:
            setattr(task, field, data[field])
    if "tags" in data:
        task.tags = _resolve_tags(data["tags"])
    db.session.commit()
    return task


def delete_task(task_id):
    task = get_task(task_id)
    db.session.delete(task)
    db.session.commit()
