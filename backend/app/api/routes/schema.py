"""SIEM schema contract."""

from fastapi import APIRouter, Depends, Request

from app.dependencies.services import get_schema_service
from app.schemas.common import ApiResponse
from app.schemas.schema import SchemaResponse
from app.services.schema import SchemaService

router = APIRouter(tags=["schema"])


@router.get("/schema", response_model=ApiResponse[SchemaResponse], summary="Get available SIEM schema")
async def schema(
    request: Request,
    service: SchemaService = Depends(get_schema_service),
) -> ApiResponse[SchemaResponse]:
    """Return an empty schema contract until an integration is enabled."""

    result = await service.get_schema()
    return ApiResponse.ok(data=result, request_id=request.state.request_id)
