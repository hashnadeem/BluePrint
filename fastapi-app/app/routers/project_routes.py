from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.dependencies import get_db
from app.schemas import ProjectCreate, ProjectUpdate, ProjectOut
from app.services import project_service
from app.utils.response import success_response
from app.utils.pagination import paginate_query

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.post("")
def create_project(payload: ProjectCreate, db: Session = Depends(get_db)):
    project = project_service.create_project(db, payload)
    return success_response(ProjectOut.model_validate(project), "Project created", 201)


@router.get("")
def list_projects(
    status: Optional[str] = None,
    owner_id: Optional[int] = None,
    search: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = project_service.list_projects_query(db, status=status, owner_id=owner_id, search=search)
    items, meta = paginate_query(query, page, page_size)
    return success_response([ProjectOut.model_validate(p) for p in items], "Projects retrieved", meta=meta)


@router.get("/{project_id}")
def get_project(project_id: int, db: Session = Depends(get_db)):
    project = project_service.get_project(db, project_id)
    return success_response(ProjectOut.model_validate(project), "Project retrieved")


@router.patch("/{project_id}")
def update_project(project_id: int, payload: ProjectUpdate, db: Session = Depends(get_db)):
    project = project_service.update_project(db, project_id, payload)
    return success_response(ProjectOut.model_validate(project), "Project updated")


@router.delete("/{project_id}")
def delete_project(project_id: int, db: Session = Depends(get_db)):
    project_service.delete_project(db, project_id)
    return success_response(None, "Project deleted")
