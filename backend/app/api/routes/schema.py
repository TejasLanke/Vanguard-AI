"""SIEM schema contract."""

from fastapi import APIRouter, Depends, Query, Request

from app.dependencies.services import get_schema_service
from app.schemas.common import ApiResponse
from app.schemas.schema import SchemaResponse
from app.services.schema import SchemaService

router = APIRouter(tags=["schema"])


@router.get(
    "/schema", response_model=ApiResponse[SchemaResponse], summary="Get available SIEM schema"
)
async def schema(
    request: Request,
    index: str = Query(..., min_length=1, max_length=255, pattern=r"^[A-Za-z0-9_.*,-]+$"),
    refresh: bool = Query(default=False),
    service: SchemaService = Depends(get_schema_service),
) -> ApiResponse[SchemaResponse]:
    """Return mappings for a selected index, with optional cache refresh."""

    result = await service.get_schema(index=index, refresh=refresh)
    return ApiResponse.ok(data=result, request_id=request.state.request_id)
