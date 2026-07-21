"""Conversation orchestration between API requests, context, agent, and tools."""

from app.ai.agent import GeminiAgent
from app.ai.context import ContextManager
from app.ai.models import AgentTurn
from app.schemas.chat import ChatRequest


class ConversationOrchestrator:
    """Coordinate short-term context and provider-specific agent execution."""

    def __init__(self, agent: GeminiAgent, context: ContextManager) -> None:
        self.agent = agent
        self.context = context

    async def handle(self, payload: ChatRequest) -> AgentTurn:
        """Handle one prompt and record only safe conversational text."""

        conversation = self.context.get_or_create(
            str(payload.conversation_id) if payload.conversation_id else None
        )
        contents = self.context.contents_for(conversation, payload.message)
        answer = await self.agent.answer(contents)
        self.context.record(conversation, payload.message, answer.summary)
        return AgentTurn(conversation_id=conversation.conversation_id, answer=answer)
