"""Report generation contract."""

from fastapi import APIRouter, Depends, Request

from app.dependencies.services import get_report_service
from app.schemas.common import ApiResponse
from app.schemas.report import ReportRequest, ReportResponse
from app.services.report import ReportService

router = APIRouter(tags=["reports"])


@router.post("/report", response_model=ApiResponse[ReportResponse], summary="Request an investigation report")
async def report(
    payload: ReportRequest,
    request: Request,
    service: ReportService = Depends(get_report_service),
) -> ApiResponse[ReportResponse]:
    """Return a placeholder report job response."""

    result = await service.create_report(payload)
    return ApiResponse.ok(data=result, request_id=request.state.request_id)
