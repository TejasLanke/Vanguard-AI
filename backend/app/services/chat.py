"""Conversation service facade."""

from app.ai.orchestrator import ConversationOrchestrator
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.persistent_session import PersistentSessionService


class ChatService:
    """Keep the HTTP layer independent from the AI provider."""

    def __init__(
        self, orchestrator: ConversationOrchestrator, sessions: PersistentSessionService
    ) -> None:
        self.orchestrator = orchestrator
        self.sessions = sessions

    async def respond(self, payload: ChatRequest) -> ChatResponse:
        """Run the provider-agnostic conversation workflow."""

        if payload.conversation_id:
            history = await self.sessions.context_messages(str(payload.conversation_id))
            self.orchestrator.context.restore(str(payload.conversation_id), history)
        result = await self.orchestrator.handle(payload)
        response = ChatResponse(
            conversation_id=result.conversation_id, status="completed", **result.answer.model_dump()
        )
        await self.sessions.record_turn(payload, result.answer, result.conversation_id)
        return response
