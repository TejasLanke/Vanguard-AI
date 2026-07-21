"""Agent DTOs independent of Gemini or another provider."""

from datetime import datetime

from pydantic import BaseModel, Field


class AgentAnswer(BaseModel):
    """User-facing answer shape returned by the orchestrator."""

    summary: str
    key_findings: list[str] = Field(default_factory=list)
    statistics: dict[str, object] = Field(default_factory=dict)
    suggested_next_investigation: str | None = None
    tools_used: list[str] = Field(default_factory=list)
    tool_results: list["ToolExecution"] = Field(default_factory=list)


class ToolExecution(BaseModel):
    """Safe, structured record of a tool call for downstream reporting."""

    name: str
    arguments: dict[str, object] = Field(default_factory=dict)
    result: dict[str, object] = Field(default_factory=dict)
    created_at: datetime


class AgentTurn(BaseModel):
    """Provider-neutral result for one conversation turn."""

    conversation_id: str
    answer: AgentAnswer
