"""Conversation service facade."""

from app.ai.orchestrator import ConversationOrchestrator
from app.charts.builders import ChartBuilder
from app.charts.models import ChartSpec
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.persistent_session import PersistentSessionService


class ChatService:
    """Keep the HTTP layer independent from the AI provider."""

    def __init__(
        self,
        orchestrator: ConversationOrchestrator,
        sessions: PersistentSessionService,
        chart_builder: ChartBuilder,
    ) -> None:
        self.orchestrator = orchestrator
        self.sessions = sessions
        self.chart_builder = chart_builder

    async def respond(self, payload: ChatRequest) -> ChatResponse:
        """Run the provider-agnostic conversation workflow."""

        if payload.conversation_id:
            history = await self.sessions.context_messages(str(payload.conversation_id))
            self.orchestrator.context.restore(str(payload.conversation_id), history)
        result = await self.orchestrator.handle(payload)
        charts: list[ChartSpec] = []
        if "generate" in payload.message.lower():
            tool_results = result.answer.tool_results
            if not tool_results and payload.conversation_id:
                tool_results = await self.sessions.tool_results(str(payload.conversation_id))
            charts = self.chart_builder.build(tool_results)
            requested_type = self._requested_chart_type(payload.message)
            if requested_type:
                for chart in charts:
                    if chart.available:
                        chart.chart_type = requested_type
        response = ChatResponse(
            conversation_id=result.conversation_id,
            status="completed",
            charts=charts,
            **result.answer.model_dump(),
        )
        await self.sessions.record_turn(payload, result.answer, result.conversation_id)
        return response

    @staticmethod
    def _requested_chart_type(message: str) -> str | None:
        normalized = message.lower()
        if any(term in normalized for term in ("pie", "distribution", "proportion")):
            return "pie"
        if any(term in normalized for term in ("line", "trend", "time series", "over time")):
            return "line"
        if any(term in normalized for term in ("bar", "top ", "compare")):
            return "bar"
        return None
