"""Persistent investigation-session application service."""

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.models import AgentAnswer
from app.ai.models import ToolExecution
from app.core.exceptions import NotFoundException
from app.database.repositories import SessionRepository
from app.schemas.chat import ChatRequest
from app.sessions.models import (
    InvestigationSession,
    SessionMessage,
    SessionSummary,
    SessionToolCall,
    TimelineEvent,
)


class PersistentSessionService:
    def __init__(self, db: AsyncSession, user_id: UUID) -> None:
        self.db = db
        self.user_id = user_id
        self.repository = SessionRepository(db)

    async def record_turn(self, payload: ChatRequest, answer: AgentAnswer, session_id: str) -> None:
        identifier = UUID(session_id)
        session = await self.repository.get(identifier, self.user_id)
        if session is None:
            session = await self.repository.create(self.user_id, identifier)
        await self.repository.add_turn(
            session,
            payload.message,
            answer.summary,
            [item.model_dump() for item in answer.tool_results],
            answer.key_findings,
            answer.statistics,
        )
        await self.db.commit()

    async def context_messages(self, session_id: str) -> list[dict[str, str]]:
        session = await self.repository.get(UUID(session_id), self.user_id)
        if session is None:
            return []
        return [
            {"role": "model" if message.role == "assistant" else "user", "content": message.content}
            for message in session.messages
        ]

    async def tool_results(self, session_id: str) -> list[ToolExecution]:
        session = await self.repository.get(UUID(session_id), self.user_id)
        if session is None:
            return []
        return [
            ToolExecution(
                name=item.name,
                arguments=item.arguments,
                result=item.result,
                created_at=item.created_at,
            )
            for item in session.tool_calls
        ]

    async def get(self, session_id: str) -> InvestigationSession:
        session = await self.repository.get(UUID(session_id), self.user_id)
        if session is None:
            raise NotFoundException("Investigation session was not found.")
        return self._to_domain(session)

    async def list(self) -> list[SessionSummary]:
        sessions = await self.repository.list_sessions(self.user_id)
        return [
                SessionSummary(
                    session_id=str(item.id),
                    title=str(item.metadata_json.get("title", f"Investigation {str(item.id)[:8]}")),
                created_at=item.created_at,
                updated_at=item.updated_at,
                message_count=len(item.messages) // 2,
                finding_count=len(item.metadata_json.get("findings", [])),
                report_count=len(item.reports),
                report_ids=[str(report.id) for report in item.reports],
            )
            for item in sessions
        ]

    async def rename(self, session_id: str, title: str) -> SessionSummary:
        session = await self.repository.get(UUID(session_id), self.user_id)
        if session is None:
            raise NotFoundException("Investigation session was not found.")
        await self.repository.rename(session, title.strip())
        await self.db.commit()
        return SessionSummary(
            session_id=str(session.id),
            title=title.strip(),
            created_at=session.created_at,
            updated_at=session.updated_at,
            message_count=len(session.messages) // 2,
            finding_count=len(session.metadata_json.get("findings", [])),
            report_count=len(session.reports),
            report_ids=[str(report.id) for report in session.reports],
        )

    async def delete(self, session_id: str) -> None:
        session = await self.repository.get(UUID(session_id), self.user_id)
        if session is None:
            raise NotFoundException("Investigation session was not found.")
        await self.db.delete(session)
        await self.db.commit()

    @staticmethod
    def _to_domain(item) -> InvestigationSession:
        timeline: list[TimelineEvent] = []
        for message in item.messages:
            timeline.append(
                TimelineEvent(
                    id=str(message.id),
                    timestamp=message.created_at,
                    label=f"{message.role.title()} message",
                    detail=message.content,
                    kind="user" if message.role == "user" else "finding",
                )
            )
        for call in item.tool_calls:
            timeline.append(
                TimelineEvent(
                    id=str(call.id),
                    timestamp=call.created_at,
                    label=f"Executed {call.name}",
                    detail="Structured tool result recorded.",
                    kind="tool",
                )
            )
        user_messages = [
            SessionMessage(role="user", content=message.content, created_at=message.created_at)
            for message in item.messages
            if message.role == "user"
        ]
        ai_responses = [
            SessionMessage(role="assistant", content=message.content, created_at=message.created_at)
            for message in item.messages
            if message.role == "assistant"
        ]
        return InvestigationSession(
            session_id=str(item.id),
            created_at=item.created_at,
            updated_at=item.updated_at,
            messages=[
                SessionMessage(
                    role=message.role,
                    content=message.content,
                    created_at=message.created_at,
                )
                for message in sorted(item.messages, key=lambda value: value.created_at)
            ],
            user_messages=user_messages,
            ai_responses=ai_responses,
            tool_calls=[
                SessionToolCall(
                    name=call.name,
                    arguments=call.arguments,
                    result=call.result,
                    created_at=call.created_at,
                )
                for call in item.tool_calls
            ],
            findings=[str(value) for value in item.metadata_json.get("findings", [])],
            statistics=item.metadata_json.get("statistics", {}),
            timeline=sorted(timeline, key=lambda event: event.timestamp),
            generated_reports=[str(report.id) for report in item.reports],
        )
