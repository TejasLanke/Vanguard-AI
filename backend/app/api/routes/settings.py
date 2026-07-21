"""Workspace settings contract."""

from fastapi import APIRouter, Depends, Request
from app.auth.dependencies import get_current_user
from app.database.models import User

from app.dependencies.services import get_settings_service
from app.schemas.common import ApiResponse
from app.schemas.settings import SettingsResponse, SettingsUpdateRequest
from app.services.settings import PersistentSettingsService

router = APIRouter(tags=["settings"])


@router.get(
    "/settings", response_model=ApiResponse[SettingsResponse], summary="Get workspace settings"
)
async def get_settings(
    request: Request,
    service: PersistentSettingsService = Depends(get_settings_service),
    _: User = Depends(get_current_user),
) -> ApiResponse[SettingsResponse]:
    """Return UI-safe process-local settings."""

    result = await service.get_settings()
    return ApiResponse.ok(data=result, request_id=request.state.request_id)


@router.put(
    "/settings", response_model=ApiResponse[SettingsResponse], summary="Update workspace settings"
)
async def update_settings(
    payload: SettingsUpdateRequest,
    request: Request,
    service: PersistentSettingsService = Depends(get_settings_service),
    _: User = Depends(get_current_user),
) -> ApiResponse[SettingsResponse]:
    """Validate and echo settings without persisting them."""

    result = await service.update_settings(payload)
    return ApiResponse.ok(data=result, request_id=request.state.request_id)
