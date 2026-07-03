from app.database.db import db
from app.models import Project, User
from app.utils.errors import NotFoundError


def create_project(data):
    if not User.query.get(data["owner_id"]):
        raise NotFoundError(f"Owner user {data['owner_id']} not found")

    project = Project(
        name=data["name"],
        description=data.get("description"),
        owner_id=data["owner_id"],
        status=data.get("status", "active"),
    )
    db.session.add(project)
    db.session.commit()
    return project


def get_project(project_id):
    project = Project.query.get(project_id)
    if not project:
        raise NotFoundError(f"Project {project_id} not found")
    return project


def list_projects_query(filters):
    """Returns a SQLAlchemy query (not yet executed) so routes can paginate it."""
    query = Project.query
    if filters.get("status"):
        query = query.filter(Project.status == filters["status"])
    if filters.get("owner_id"):
        query = query.filter(Project.owner_id == filters["owner_id"])
    if filters.get("search"):
        term = f"%{filters['search']}%"
        query = query.filter(Project.name.ilike(term))
    return query.order_by(Project.id)


def update_project(project_id, data):
    project = get_project(project_id)
    for field in ("name", "description", "status"):
        if field in data:
            setattr(project, field, data[field])
    db.session.commit()
    return project


def delete_project(project_id):
    project = get_project(project_id)
    db.session.delete(project)  # cascades to tasks -> comments/tags via relationship config
    db.session.commit()
