"""Chat request and response contracts."""

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    conversation_id: str | None = Field(default=None, max_length=128)
    connection: str = Field(default="elastic", pattern="^(elastic|wazuh)$")


class ChatResponse(BaseModel):
    conversation_id: str
    status: str
    assistant_message: str
    generated_query: str | None = None
