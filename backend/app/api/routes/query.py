"""Query generation and execution contract."""

from fastapi import APIRouter, Depends, Request

from app.dependencies.services import get_elastic_service
from app.schemas.common import ApiResponse
from app.schemas.query import QueryRequest, QueryResponse
from app.services.elastic import ElasticService

router = APIRouter(tags=["investigation"])


@router.post("/query", response_model=ApiResponse[QueryResponse], summary="Prepare a SIEM query")
async def query(
    payload: QueryRequest,
    request: Request,
    service: ElasticService = Depends(get_elastic_service),
) -> ApiResponse[QueryResponse]:
    """Return a placeholder query response; no query is generated or executed yet."""

    result = await service.prepare_query(payload)
    return ApiResponse.ok(data=result, request_id=request.state.request_id)
