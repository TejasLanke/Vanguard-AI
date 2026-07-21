"""Generate reports from stored structured investigation data."""

import logging
from datetime import UTC, datetime
from uuid import uuid4

from app.charts.builders import ChartBuilder
from app.ai.models import ToolExecution
from app.reports.models import ReportDocument, ReportRequest
from app.reports.templates import get_template
from app.sessions.models import InvestigationSession

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Transform a completed session into a reproducible report document."""

    def __init__(self, chart_builder: ChartBuilder) -> None:
        self.chart_builder = chart_builder

    def generate(self, session: InvestigationSession, request: ReportRequest) -> ReportDocument:
        generated_at = datetime.now(UTC)
        summary = (
            session.ai_responses[-1].content
            if session.ai_responses
            else "No executive summary is available."
        )
        evidence = [
            {"tool": call.name, "arguments": call.arguments, "result": call.result}
            for call in session.tool_calls
        ]
        charts = self.chart_builder.build(
            [
                ToolExecution(
                    name=item.name,
                    arguments=item.arguments,
                    result=item.result,
                    created_at=item.created_at,
                )
                for item in session.tool_calls
            ]
        )
        analysis = "The report reflects the structured findings captured during this investigation session."
        recommendations = (
            ["Continue the investigation with a focused follow-up query."]
            if session.ai_responses
            else []
        )
        if session.timeline:
            scope = f"Session {session.session_id} from {session.created_at.isoformat()} through {session.updated_at.isoformat()} with {len(session.user_messages)} user request(s)."
        else:
            scope = f"Session {session.session_id} contains no recorded investigation activity."
        document = ReportDocument(
            report_id=str(uuid4()),
            session_id=session.session_id,
            title=request.title,
            template=get_template(request.template).display_name,
            generated_at=generated_at,
            executive_summary=summary,
            investigation_scope=scope,
            timeline=session.timeline,
            findings=session.findings,
            evidence=evidence,
            statistics=session.statistics,
            charts=charts,
            ai_analysis=analysis,
            recommendations=recommendations,
            appendix={
                "tool_names": sorted({item.name for item in session.tool_calls}),
                "generated_at": generated_at.isoformat(),
            },
        )
        logger.info(
            "report_generated",
            extra={"session_id": session.session_id, "report_id": document.report_id},
        )
        return document
