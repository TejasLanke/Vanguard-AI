"""Report document contracts."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.charts.models import ChartSpec
from app.sessions.models import TimelineEvent


class ReportRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=128)
    title: str = Field(default="SOC Investigation Report", min_length=1, max_length=200)
    template: Literal["soc_investigation"] = "soc_investigation"
    export_format: Literal["html", "pdf"] = "html"


class ReportDocument(BaseModel):
    report_id: str
    session_id: str
    title: str
    template: str
    generated_at: datetime
    executive_summary: str
    investigation_scope: str
    timeline: list[TimelineEvent] = Field(default_factory=list)
    findings: list[str] = Field(default_factory=list)
    evidence: list[dict[str, object]] = Field(default_factory=list)
    statistics: dict[str, object] = Field(default_factory=dict)
    charts: list[ChartSpec] = Field(default_factory=list)
    ai_analysis: str
    recommendations: list[str] = Field(default_factory=list)
    appendix: dict[str, object] = Field(default_factory=dict)


class ReportResponse(BaseModel):
    report_id: str
    status: Literal["completed"]
    title: str
    session_id: str
    export_format: Literal["html", "pdf"]
    document: ReportDocument
