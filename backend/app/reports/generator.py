"""Generate AI-authored reports from stored investigation data."""

import json
import logging
from datetime import UTC, datetime
from uuid import uuid4

from pydantic import BaseModel, Field

from app.ai.models import ToolExecution
from app.charts.builders import ChartBuilder
from app.clients.gemini import GeminiClient
from app.core.exceptions import ExternalAPIException
from app.reports.models import ReportDocument, ReportRequest
from app.reports.templates import get_template
from app.sessions.models import InvestigationSession

logger = logging.getLogger(__name__)


class ReportNarrative(BaseModel):
    executive_summary: str = Field(min_length=1)
    ai_analysis: str = Field(min_length=1)


class ReportGenerator:
    """Transform persisted investigation evidence into an AI-authored report document."""

    def __init__(self, chart_builder: ChartBuilder, gemini: GeminiClient) -> None:
        self.chart_builder = chart_builder
        self.gemini = gemini

    async def generate(self, session: InvestigationSession, request: ReportRequest) -> ReportDocument:
        generated_at = datetime.now(UTC)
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
        narrative = await self._generate_narrative(session)
        scope = (
            f"Session {session.session_id} from {session.created_at.isoformat()} through "
            f"{session.updated_at.isoformat()} with {len(session.user_messages)} user request(s)."
            if session.timeline
            else f"Session {session.session_id} contains no recorded investigation activity."
        )
        document = ReportDocument(
            report_id=request.report_id or str(uuid4()),
            session_id=session.session_id,
            title=request.title,
            template=get_template(request.template).display_name,
            generated_at=generated_at,
            executive_summary=narrative.executive_summary,
            investigation_scope=scope,
            timeline=session.timeline,
            evidence=evidence,
            statistics=session.statistics,
            charts=charts,
            ai_analysis=narrative.ai_analysis,
            appendix={
                "tool_names": sorted({item.name for item in session.tool_calls}),
                "generated_at": generated_at.isoformat(),
            },
        )
        logger.info("report_generated", extra={"session_id": session.session_id, "report_id": document.report_id})
        return document

    async def _generate_narrative(self, session: InvestigationSession) -> ReportNarrative:
        """Ask Gemini to write the report sections from persisted investigation evidence only."""

        context = {
            "user_requests": [message.content for message in session.user_messages[-8:]],
            "assistant_responses": [message.content for message in session.ai_responses[-8:]],
            "findings": session.findings,
            "statistics": session.statistics,
            "timeline": [event.model_dump(mode="json") for event in session.timeline[-30:]],
            "tool_evidence": [
                {"name": call.name, "arguments": call.arguments, "result": call.result}
                for call in session.tool_calls[-20:]
            ],
        }
        prompt = (
            "Create an investigation report narrative from the supplied evidence. "
            "Use only facts present in the evidence; explicitly qualify uncertainty. "
            "Return JSON only with exactly two Markdown-capable string fields: "
            "executive_summary and ai_analysis.\n\n"
            f"Evidence:\n{json.dumps(context, default=str)}"
        )
        response = await self.gemini.generate_text(
            prompt,
            "You are a senior SOC analyst writing a concise, factual investigation report.",
        )
        try:
            return ReportNarrative.model_validate_json(self._json_object(response))
        except Exception as exc:
            raise ExternalAPIException(
                "Gemini returned an invalid report narrative.",
                code="gemini_error",
                status_code=502,
            ) from exc

    @staticmethod
    def _json_object(value: str) -> str:
        stripped = value.strip()
        if stripped.startswith("```"):
            stripped = stripped.split("\n", 1)[1] if "\n" in stripped else ""
            stripped = stripped.rsplit("```", 1)[0].strip()
        start, end = stripped.find("{"), stripped.rfind("}")
        return stripped[start : end + 1] if start >= 0 and end > start else stripped
