"""Conversation API contract."""

from fastapi import APIRouter, Depends, Request
from app.auth.dependencies import get_current_user
from app.database.models import User

from app.dependencies.services import get_chat_service
from app.schemas.chat import ChatRequest, ChatResponse
from app.schemas.common import ApiResponse
from app.services.chat import ChatService

router = APIRouter(tags=["investigation"])


@router.post(
    "/chat", response_model=ApiResponse[ChatResponse], summary="Submit an investigation prompt"
)
async def chat(
    payload: ChatRequest,
    request: Request,
    service: ChatService = Depends(get_chat_service),
    _: User = Depends(get_current_user),
) -> ApiResponse[ChatResponse]:
    """Run the AI agent through the service-owned tool registry."""

    result = await service.respond(payload)
    return ApiResponse.ok(data=result, request_id=request.state.request_id)
