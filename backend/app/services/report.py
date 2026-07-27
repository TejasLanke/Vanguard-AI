"""Report orchestration service."""

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundException
from app.reports.exporter import ReportExporter
from app.reports.generator import ReportGenerator
from app.reports.models import ReportRequest, ReportResponse
from app.database.repositories import ReportRepository
from app.services.persistent_session import PersistentSessionService


class ReportService:
    """Coordinates sessions, generation, storage, and exports."""

    def __init__(
        self, db: AsyncSession, user_id: UUID, generator: ReportGenerator, exporter: ReportExporter
    ) -> None:
        self.db = db
        self.user_id = user_id
        self.sessions = PersistentSessionService(db, user_id)
        self.generator = generator
        self.exporter = exporter
        self.reports = ReportRepository(db)

    async def create_report(self, payload: ReportRequest) -> ReportResponse:
        session = await self.sessions.get(payload.session_id)
        document = await self.generator.generate(session, payload)
        if payload.report_id:
            await self.reports.update(
                UUID(payload.report_id), self.user_id, document.title, document.template, document.model_dump(mode="json")
            )
        else:
            await self.reports.create(
                await self.reports_session(session.session_id),
                document.title,
                document.template,
                document.model_dump(mode="json"),
            )
        await self.db.commit()
        return ReportResponse(
            report_id=document.report_id,
            status="completed",
            title=document.title,
            session_id=document.session_id,
            export_format=payload.export_format,
            document=document,
        )

    async def reports_session(self, session_id: str):
        session = await self.sessions.repository.get(UUID(session_id), self.user_id)
        if session is None:
            raise NotFoundException("Investigation session was not found.")
        return session

    async def get_report(self, report_id: str):
        report = await self.reports.get(UUID(report_id), self.user_id)
        if report is None:
            raise NotFoundException("Report was not found.")
        from app.reports.models import ReportDocument

        return ReportDocument.model_validate(report.document)

    async def export_report(self, report_id: str, export_format: str) -> tuple[bytes, str, str]:
        document = await self.get_report(report_id)
        result = self.exporter.export(document, export_format)
        await self.reports.add_export(UUID(report_id), export_format)
        await self.db.commit()
        return result
