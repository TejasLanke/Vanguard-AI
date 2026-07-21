"""Saved SIEM connection API."""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_current_user
from app.database.models import User
from app.database.session import get_db
from app.schemas.common import ApiResponse
from uuid import UUID

from app.schemas.connections import SavedConnectionRequest, SavedConnectionResponse
from app.schemas.elastic import ConnectionTestResponse
from app.clients.elastic import ElasticClient
from app.services.elastic import ElasticService
from app.core.config import get_settings
from app.services.connections import ConnectionService

router = APIRouter(prefix="/connections", tags=["connections"])


@router.get("", response_model=ApiResponse[list[SavedConnectionResponse]])
async def list_connections(
    request: Request, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)
) -> ApiResponse[list[SavedConnectionResponse]]:
    return ApiResponse.ok(
        data=await ConnectionService(db).list(user.id), request_id=request.state.request_id
    )


@router.post("", response_model=ApiResponse[SavedConnectionResponse])
async def create_connection(
    payload: SavedConnectionRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ApiResponse[SavedConnectionResponse]:
    return ApiResponse.ok(
        data=await ConnectionService(db).create(user.id, payload),
        request_id=request.state.request_id,
    )


@router.post("/test", response_model=ApiResponse[ConnectionTestResponse])
async def test_connection(
    payload: SavedConnectionRequest,
    request: Request,
    _: User = Depends(get_current_user),
) -> ApiResponse[ConnectionTestResponse]:
    """Test the supplied connection without persisting its credentials."""

    settings = get_settings()
    result = await ElasticService(
        ElasticClient(
            payload.url,
            payload.username,
            payload.password,
            payload.api_key,
            settings.request_timeout,
            payload.verify_ssl,
        )
    ).test_connection()
    return ApiResponse.ok(data=result, request_id=request.state.request_id)


@router.put("/{connection_id}", response_model=ApiResponse[SavedConnectionResponse])
async def update_connection(
    connection_id: UUID,
    payload: SavedConnectionRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ApiResponse[SavedConnectionResponse]:
    return ApiResponse.ok(
        data=await ConnectionService(db).update(user.id, connection_id, payload),
        request_id=request.state.request_id,
    )


@router.post("/{connection_id}/test", response_model=ApiResponse[ConnectionTestResponse])
async def test_saved_connection(
    connection_id: UUID,
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ApiResponse[ConnectionTestResponse]:
    """Test a saved connection without exposing its encrypted credentials."""

    saved = await ConnectionService(db).resolve_by_id(user.id, connection_id)
    settings = get_settings()
    result = await ElasticService(
        ElasticClient(
            saved["url"],
            saved["username"],
            saved["password"],
            saved["api_key"],
            settings.request_timeout,
            saved["verify_ssl"],
        )
    ).test_connection()
    return ApiResponse.ok(data=result, request_id=request.state.request_id)
