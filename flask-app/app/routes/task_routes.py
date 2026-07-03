from flask import Blueprint, request, current_app
from marshmallow import ValidationError as MarshmallowValidationError
from app.services import task_service, audit_service
from app.validation import TaskCreateSchema, TaskUpdateSchema
from app.utils.response import success_response
from app.utils.errors import ValidationError
from app.utils.pagination import paginate_query
from app.utils.background import run_in_background

bp = Blueprint("tasks", __name__, url_prefix="/api/tasks")


@bp.post("")
def create_task():
    try:
        data = TaskCreateSchema().load(request.get_json(force=True, silent=True) or {})
    except MarshmallowValidationError as e:
        raise ValidationError("Invalid task data", errors=e.messages)

    task = task_service.create_task(data)

    # Background task: audit log write does not block this response
    run_in_background(
        current_app._get_current_object(),
        audit_service.write_audit_entry,
        action="create", entity_type="task", entity_id=task.id,
        actor_id=data.get("assignee_id"), details={"title": task.title},
    )

    return success_response(task.to_dict(), "Task created", 201)


@bp.get("")
def list_tasks():
    """The endpoint that demonstrates filtering + searching + pagination together:
    GET /api/tasks?status=todo&priority=high&search=login&page=1&page_size=10
    """
    filters = {
        "project_id": request.args.get("project_id", type=int),
        "status": request.args.get("status"),
        "priority": request.args.get("priority"),
        "assignee_id": request.args.get("assignee_id", type=int),
        "search": request.args.get("search"),
    }
    query = task_service.list_tasks_query(filters)
    items, meta = paginate_query(query, request.args)
    return success_response([t.to_dict() for t in items], "Tasks retrieved", meta=meta)


@bp.get("/<int:task_id>")
def get_task(task_id):
    task = task_service.get_task(task_id)
    return success_response(task.to_dict(include_comments=True), "Task retrieved")


@bp.patch("/<int:task_id>")
def update_task(task_id):
    try:
        data = TaskUpdateSchema().load(request.get_json(force=True, silent=True) or {}, partial=True)
    except MarshmallowValidationError as e:
        raise ValidationError("Invalid task data", errors=e.messages)

    task = task_service.update_task(task_id, data)

    run_in_background(
        current_app._get_current_object(),
        audit_service.write_audit_entry,
        action="update", entity_type="task", entity_id=task.id, details={"fields": list(data.keys())},
    )

    return success_response(task.to_dict(), "Task updated")


@bp.delete("/<int:task_id>")
def delete_task(task_id):
    app_obj = current_app._get_current_object()
    task_service.delete_task(task_id)

    run_in_background(
        app_obj, audit_service.write_audit_entry,
        action="delete", entity_type="task", entity_id=task_id,
    )

    return success_response(None, "Task deleted")
