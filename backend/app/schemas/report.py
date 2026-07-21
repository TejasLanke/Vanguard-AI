"""Report generation contracts."""

from pydantic import BaseModel, Field


class ReportRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    report_type: str = Field(default="investigation", pattern="^(investigation|executive|malware|authentication)$")
    conversation_id: str | None = None
    export_format: str = Field(default="html", pattern="^(html|pdf)$")


class ReportResponse(BaseModel):
    report_id: str
    status: str
    title: str
    export_format: str
