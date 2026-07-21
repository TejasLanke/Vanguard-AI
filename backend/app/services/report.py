"""Report service seam."""

from uuid import uuid4

from app.schemas.report import ReportRequest, ReportResponse


class ReportService:
    """Owns future report orchestration; currently creates no report artifact."""

    async def create_report(self, payload: ReportRequest) -> ReportResponse:
        """Return a placeholder report job."""

        return ReportResponse(report_id=str(uuid4()), status="not_implemented", title=payload.title, export_format=payload.export_format)
