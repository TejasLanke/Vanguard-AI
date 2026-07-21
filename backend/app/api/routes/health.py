"""Health and version endpoints."""

from fastapi import APIRouter, Request

from app.core.config import get_settings
from app.schemas.common import ApiResponse
from app.schemas.health import HealthResponse, VersionResponse

router = APIRouter(tags=["system"])


@router.get("/health", response_model=ApiResponse[HealthResponse], summary="Get service health")
@router.get("/api/health", response_model=ApiResponse[HealthResponse], include_in_schema=False)
async def health(request: Request) -> ApiResponse[HealthResponse]:
    """Return process health without probing external dependencies."""

    settings = get_settings()
    return ApiResponse.ok(
        data=HealthResponse(status="healthy", environment=settings.environment),
        request_id=request.state.request_id,
    )


@router.get("/version", response_model=ApiResponse[VersionResponse], summary="Get API version")
async def version(request: Request) -> ApiResponse[VersionResponse]:
    """Return the backend contract version."""

    settings = get_settings()
    return ApiResponse.ok(
        data=VersionResponse(version=settings.app_version),
        request_id=request.state.request_id,
    )
