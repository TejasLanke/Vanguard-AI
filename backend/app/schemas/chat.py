"""Chat request and response contracts."""

from pydantic import BaseModel, Field
from uuid import UUID

from app.ai.models import ToolExecution
from app.charts.models import ChartSpec


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    conversation_id: UUID | None = None
    connection: str = Field(default="elastic", pattern="^(elastic|wazuh)$")


class ChatResponse(BaseModel):
    conversation_id: str
    status: str
    summary: str
    key_findings: list[str] = Field(default_factory=list)
    statistics: dict[str, object] = Field(default_factory=dict)
    suggested_next_investigation: str | None = None
    tools_used: list[str] = Field(default_factory=list)
    tool_results: list[ToolExecution] = Field(default_factory=list)
    charts: list[ChartSpec] = Field(default_factory=list)
