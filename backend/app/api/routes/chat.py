"""Conversation API contract."""

from fastapi import APIRouter, Depends, Request

from app.dependencies.services import get_chat_service
from app.schemas.chat import ChatRequest, ChatResponse
from app.schemas.common import ApiResponse
from app.services.chat import ChatService

router = APIRouter(tags=["investigation"])


@router.post("/chat", response_model=ApiResponse[ChatResponse], summary="Submit an investigation prompt")
async def chat(
    payload: ChatRequest,
    request: Request,
    service: ChatService = Depends(get_chat_service),
) -> ApiResponse[ChatResponse]:
    """Return a contract-shaped placeholder response for a future agent workflow."""

    result = await service.respond(payload)
    return ApiResponse.ok(data=result, request_id=request.state.request_id)
