from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies import get_async_db
from app.services import async_report_service
from app.utils.response import success_response

router = APIRouter(prefix="/api/async/projects", tags=["reports-async"])


@router.get("/{project_id}/report")
async def get_project_report_async(project_id: int, db: AsyncSession = Depends(get_async_db)):
    """The async version of requirement 6's report generation feature —
    async endpoint, async service layer, async DB operations, all the way through."""
    report = await async_report_service.generate_project_report_async(db, project_id)
    return success_response(report, "Report generated (async)")
