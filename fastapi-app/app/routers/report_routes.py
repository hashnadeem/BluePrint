from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.dependencies import get_db
from app.services import report_service
from app.utils.response import success_response

router = APIRouter(prefix="/api/projects", tags=["reports"])


@router.get("/{project_id}/report")
def get_project_report(project_id: int, db: Session = Depends(get_db)):
    """Synchronous, blocking aggregation — regular `def`, so FastAPI runs it in
    its threadpool. The client still waits for the full result either way."""
    report = report_service.generate_project_report(db, project_id)
    return success_response(report, "Report generated")
