"""Saved SIEM connection API."""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_current_user
from app.database.models import User
from app.database.session import get_db
from app.schemas.common import ApiResponse
from app.schemas.connections import SavedConnectionRequest, SavedConnectionResponse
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
