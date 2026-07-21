"""Investigation session contracts."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

TimelineKind = Literal["user", "tool", "finding", "report"]


class SessionMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str
    created_at: datetime


class SessionToolCall(BaseModel):
    name: str
    arguments: dict[str, object] = Field(default_factory=dict)
    result: dict[str, object] = Field(default_factory=dict)
    created_at: datetime


class TimelineEvent(BaseModel):
    id: str
    timestamp: datetime
    label: str
    detail: str
    kind: TimelineKind


class InvestigationSession(BaseModel):
    session_id: str
    created_at: datetime
    updated_at: datetime
    messages: list[SessionMessage] = Field(default_factory=list)
    user_messages: list[SessionMessage] = Field(default_factory=list)
    ai_responses: list[SessionMessage] = Field(default_factory=list)
    tool_calls: list[SessionToolCall] = Field(default_factory=list)
    findings: list[str] = Field(default_factory=list)
    statistics: dict[str, object] = Field(default_factory=dict)
    timeline: list[TimelineEvent] = Field(default_factory=list)
    generated_reports: list[str] = Field(default_factory=list)


class SessionSummary(BaseModel):
    session_id: str
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int
    finding_count: int
    report_count: int
    report_ids: list[str] = Field(default_factory=list)


class SessionRenameRequest(BaseModel):
    title: str = Field(min_length=1, max_length=120)
