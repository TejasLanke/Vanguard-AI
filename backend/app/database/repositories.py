"""Repository interfaces for persistent domain data."""

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database.models import (
    ChatMessage,
    InvestigationSession,
    Report,
    ReportExport,
    SavedConnection,
    ToolCall,
    User,
    UserSettings,
)


class UserRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def by_email(self, email: str) -> User | None:
        return await self.db.scalar(select(User).where(User.email == email.lower()))

    async def by_id(self, user_id: UUID) -> User | None:
        return await self.db.get(User, user_id)

    async def create(self, email: str, password_hash: str) -> User:
        user = User(email=email.lower(), password_hash=password_hash)
        self.db.add(user)
        await self.db.flush()
        return user


class SessionRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get(self, session_id: UUID, user_id: UUID) -> InvestigationSession | None:
        return await self.db.scalar(
            select(InvestigationSession)
            .options(
                selectinload(InvestigationSession.messages),
                selectinload(InvestigationSession.tool_calls),
                selectinload(InvestigationSession.reports),
            )
            .where(InvestigationSession.id == session_id, InvestigationSession.user_id == user_id)
        )

    async def list_sessions(self, user_id: UUID) -> list[InvestigationSession]:
        return list(
            (
                await self.db.scalars(
                    select(InvestigationSession)
                    .options(
                        selectinload(InvestigationSession.messages),
                        selectinload(InvestigationSession.tool_calls),
                        selectinload(InvestigationSession.reports),
                    )
                    .where(InvestigationSession.user_id == user_id)
                    .order_by(InvestigationSession.updated_at.desc())
                )
            ).all()
        )

    async def create(self, user_id: UUID, session_id: UUID | None = None) -> InvestigationSession:
        session = (
            InvestigationSession(id=session_id or UUID(int=0), user_id=user_id)
            if session_id
            else InvestigationSession(user_id=user_id)
        )
        self.db.add(session)
        await self.db.flush()
        return session

    async def add_turn(
        self,
        session: InvestigationSession,
        message: str,
        summary: str,
        tool_results: list[dict[str, object]],
        findings: list[str],
        statistics: dict[str, object],
    ) -> None:
        now = datetime.now(UTC)
        self.db.add_all(
            [
                ChatMessage(session_id=session.id, role="user", content=message, created_at=now),
                ChatMessage(
                    session_id=session.id,
                    role="assistant",
                    content=summary,
                    created_at=now,
                ),
                *[
                    ToolCall(
                        session_id=session.id,
                        name=str(item["name"]),
                        arguments=item.get("arguments", {}),
                        result=item.get("result", {}),
                        created_at=now,
                    )
                    for item in tool_results
                ],
            ]
        )
        session.metadata_json = {
            **({"title": session.metadata_json["title"]} if "title" in session.metadata_json else {}),
            "findings": findings,
            "statistics": statistics,
        }
        session.updated_at = now

    async def rename(self, session: InvestigationSession, title: str) -> None:
        session.metadata_json = {**session.metadata_json, "title": title}
        session.updated_at = datetime.now(UTC)


class ReportRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get(self, report_id: UUID, user_id: UUID) -> Report | None:
        return await self.db.scalar(
            select(Report)
            .options(selectinload(Report.exports))
            .join(InvestigationSession)
            .where(Report.id == report_id, InvestigationSession.user_id == user_id)
        )

    async def create(
        self, session: InvestigationSession, title: str, template: str, document: dict[str, object]
    ) -> Report:
        report = Report(
            id=UUID(str(document["report_id"])),
            session_id=session.id,
            title=title,
            template=template,
            document=document,
            created_at=datetime.now(UTC),
        )
        self.db.add(report)
        await self.db.flush()
        return report

    async def update(
        self, report_id: UUID, user_id: UUID, title: str, template: str, document: dict[str, object]
    ) -> Report:
        report = await self.get(report_id, user_id)
        if report is None:
            from app.core.exceptions import NotFoundException

            raise NotFoundException("Report was not found.")
        report.title = title
        report.template = template
        report.document = document
        report.created_at = datetime.now(UTC)
        await self.db.flush()
        return report

    async def add_export(self, report_id: UUID, export_format: str) -> None:
        self.db.add(
            ReportExport(
                report_id=report_id, export_format=export_format, created_at=datetime.now(UTC)
            )
        )


class SettingsRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get(self, user_id: UUID) -> UserSettings | None:
        return await self.db.get(UserSettings, user_id)

    async def upsert(self, user_id: UUID, values: dict[str, object]) -> UserSettings:
        settings = await self.get(user_id)
        if settings is None:
            settings = UserSettings(user_id=user_id)
            self.db.add(settings)
        for key, value in values.items():
            setattr(settings, key, value)
        await self.db.flush()
        return settings


class ConnectionRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list(self, user_id: UUID) -> list[SavedConnection]:
        return list(
            (
                await self.db.scalars(
                    select(SavedConnection)
                    .where(SavedConnection.user_id == user_id)
                    .order_by(SavedConnection.name)
                )
            ).all()
        )

    async def create(self, user_id: UUID, values: dict[str, object]) -> SavedConnection:
        connection = SavedConnection(user_id=user_id, **values)
        self.db.add(connection)
        await self.db.flush()
        return connection

    async def by_id(self, user_id: UUID, connection_id: UUID) -> SavedConnection | None:
        return await self.db.scalar(
            select(SavedConnection).where(
                SavedConnection.user_id == user_id, SavedConnection.id == connection_id
            )
        )

    async def latest_by_type(self, user_id: UUID, connection_type: str) -> SavedConnection | None:
        return await self.db.scalar(
            select(SavedConnection)
            .where(
                SavedConnection.user_id == user_id,
                SavedConnection.connection_type == connection_type,
            )
            # SavedConnection does not have timestamp columns. The primary key
            # provides a stable deterministic choice when a user stores more
            # than one connection of the same type.
            .order_by(SavedConnection.id.desc())
        )
