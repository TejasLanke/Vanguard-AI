"""Conversation orchestration seam."""

from uuid import uuid4

from app.schemas.chat import ChatRequest, ChatResponse


class ChatService:
    """Owns future conversation orchestration; currently returns contract fixtures."""

    async def respond(self, payload: ChatRequest) -> ChatResponse:
        """Return a placeholder response without invoking AI or SIEM systems."""

        return ChatResponse(conversation_id=payload.conversation_id or str(uuid4()), status="placeholder", assistant_message="The Vanguard investigation agent is not enabled yet.")
