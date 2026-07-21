"""Report generation contract."""

from typing import Literal

from fastapi import APIRouter, Depends, Request
from fastapi.responses import Response

from app.dependencies.services import get_report_service
from app.auth.dependencies import get_current_user
from app.database.models import User
from app.schemas.common import ApiResponse
from app.reports.models import ReportDocument, ReportRequest, ReportResponse
from app.services.report import ReportService

router = APIRouter(tags=["reports"])


@router.post(
    "/report", response_model=ApiResponse[ReportResponse], summary="Request an investigation report"
)
async def report(
    payload: ReportRequest,
    request: Request,
    service: ReportService = Depends(get_report_service),
    _: User = Depends(get_current_user),
) -> ApiResponse[ReportResponse]:
    """Generate a report from the stored structured session."""

    result = await service.create_report(payload)
    return ApiResponse.ok(data=result, request_id=request.state.request_id)


@router.get("/report/{report_id}", response_model=ApiResponse[ReportDocument])
async def get_report(
    report_id: str,
    request: Request,
    service: ReportService = Depends(get_report_service),
    _: User = Depends(get_current_user),
) -> ApiResponse[ReportDocument]:
    return ApiResponse.ok(
        data=await service.get_report(report_id), request_id=request.state.request_id
    )


@router.get("/report/{report_id}/export")
async def export_report(
    report_id: str,
    format: Literal["html", "pdf"] = "html",
    service: ReportService = Depends(get_report_service),
    _: User = Depends(get_current_user),
) -> Response:
    content, media_type, filename = await service.export_report(report_id, format)
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
