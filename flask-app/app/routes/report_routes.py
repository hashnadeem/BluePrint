from flask import Blueprint
from app.services import report_service
from app.utils.response import success_response

bp = Blueprint("reports", __name__, url_prefix="/api/projects")


@bp.get("/<int:project_id>/report")
def get_project_report(project_id):
    """Synchronous, time-consuming aggregation. The request blocks until the
    full report is computed and returned in this same response."""
    report = report_service.generate_project_report(project_id)
    return success_response(report, "Report generated")
