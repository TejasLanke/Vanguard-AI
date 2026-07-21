"""Elasticsearch connectivity and discovery endpoints."""

from fastapi import APIRouter, Depends, Request

from app.dependencies.services import get_elastic_service
from app.schemas.common import ApiResponse
from app.schemas.elastic import (
    ConnectionTestResponse,
    ElasticClusterResponse,
    ElasticHealthResponse,
    ElasticIndicesResponse,
)
from app.services.elastic import ElasticService

router = APIRouter(prefix="/api/elastic", tags=["elasticsearch"])


@router.get(
    "/health", response_model=ApiResponse[ElasticHealthResponse], summary="Get Elasticsearch health"
)
async def elastic_health(
    request: Request, service: ElasticService = Depends(get_elastic_service)
) -> ApiResponse[ElasticHealthResponse]:
    """Return Elasticsearch cluster health."""

    return ApiResponse.ok(data=await service.health(), request_id=request.state.request_id)


@router.get(
    "/test",
    response_model=ApiResponse[ConnectionTestResponse],
    summary="Test Elasticsearch connectivity",
)
async def elastic_test(
    request: Request, service: ElasticService = Depends(get_elastic_service)
) -> ApiResponse[ConnectionTestResponse]:
    """Run the reusable connection test used by settings flows."""

    return ApiResponse.ok(data=await service.test_connection(), request_id=request.state.request_id)


@router.get(
    "/cluster",
    response_model=ApiResponse[ElasticClusterResponse],
    summary="Get cluster information",
)
async def elastic_cluster(
    request: Request, service: ElasticService = Depends(get_elastic_service)
) -> ApiResponse[ElasticClusterResponse]:
    """Return Elasticsearch cluster metadata."""

    return ApiResponse.ok(data=await service.cluster(), request_id=request.state.request_id)


@router.get(
    "/indices",
    response_model=ApiResponse[ElasticIndicesResponse],
    summary="List Elasticsearch indices",
)
async def elastic_indices(
    request: Request, service: ElasticService = Depends(get_elastic_service)
) -> ApiResponse[ElasticIndicesResponse]:
    """Return available indices and their basic health metadata."""

    return ApiResponse.ok(data=await service.indices(), request_id=request.state.request_id)
