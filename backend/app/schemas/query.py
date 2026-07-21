"""Query preparation contracts."""

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=4000)
    connection: str = Field(default="elastic", pattern="^(elastic|wazuh)$")
    conversation_id: str | None = None


class QueryResponse(BaseModel):
    status: str
    connection: str
    query_language: str
    query: dict[str, object] | None = None
