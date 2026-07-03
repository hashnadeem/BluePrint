from flask import Blueprint, request
from marshmallow import ValidationError as MarshmallowValidationError
from app.services import project_service
from app.validation import ProjectCreateSchema, ProjectUpdateSchema
from app.utils.response import success_response
from app.utils.errors import ValidationError
from app.utils.pagination import paginate_query

bp = Blueprint("projects", __name__, url_prefix="/api/projects")


@bp.post("")
def create_project():
    try:
        data = ProjectCreateSchema().load(request.get_json(force=True, silent=True) or {})
    except MarshmallowValidationError as e:
        raise ValidationError("Invalid project data", errors=e.messages)

    project = project_service.create_project(data)
    return success_response(project.to_dict(), "Project created", 201)


@bp.get("")
def list_projects():
    """Supports filtering (status, owner_id), searching (search=), and pagination
    (page, page_size) all at once."""
    filters = {
        "status": request.args.get("status"),
        "owner_id": request.args.get("owner_id", type=int),
        "search": request.args.get("search"),
    }
    query = project_service.list_projects_query(filters)
    items, meta = paginate_query(query, request.args)
    return success_response([p.to_dict() for p in items], "Projects retrieved", meta=meta)


@bp.get("/<int:project_id>")
def get_project(project_id):
    project = project_service.get_project(project_id)
    return success_response(project.to_dict(), "Project retrieved")


@bp.patch("/<int:project_id>")
def update_project(project_id):
    try:
        data = ProjectUpdateSchema().load(request.get_json(force=True, silent=True) or {}, partial=True)
    except MarshmallowValidationError as e:
        raise ValidationError("Invalid project data", errors=e.messages)

    project = project_service.update_project(project_id, data)
    return success_response(project.to_dict(), "Project updated")


@bp.delete("/<int:project_id>")
def delete_project(project_id):
    project_service.delete_project(project_id)
    return success_response(None, "Project deleted")
