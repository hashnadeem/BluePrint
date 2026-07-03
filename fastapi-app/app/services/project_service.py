from sqlalchemy.orm import Session
from app.models import Project, User
from app.utils.errors import NotFoundError


def create_project(db: Session, data) -> Project:
    if not db.query(User).get(data.owner_id):
        raise NotFoundError(f"Owner user {data.owner_id} not found")

    project = Project(name=data.name, description=data.description, owner_id=data.owner_id, status=data.status)
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def get_project(db: Session, project_id: int) -> Project:
    project = db.query(Project).get(project_id)
    if not project:
        raise NotFoundError(f"Project {project_id} not found")
    return project


def list_projects_query(db: Session, status=None, owner_id=None, search=None):
    query = db.query(Project)
    if status:
        query = query.filter(Project.status == status)
    if owner_id:
        query = query.filter(Project.owner_id == owner_id)
    if search:
        query = query.filter(Project.name.ilike(f"%{search}%"))
    return query.order_by(Project.id)


def update_project(db: Session, project_id: int, data) -> Project:
    project = get_project(db, project_id)
    update_fields = data.model_dump(exclude_unset=True)
    for field, value in update_fields.items():
        setattr(project, field, value)
    db.commit()
    db.refresh(project)
    return project


def delete_project(db: Session, project_id: int):
    project = get_project(db, project_id)
    db.delete(project)
    db.commit()
