"""Raw Elasticsearch DSL query contracts."""

from pydantic import BaseModel, Field, field_validator


class QueryRequest(BaseModel):
    index: str = Field(min_length=1, max_length=255, pattern=r"^[A-Za-z0-9_.*,-]+$")
    query: dict[str, object] = Field(min_length=1)
    conversation_id: str | None = None

    @field_validator("query")
    @classmethod
    def require_query_body(cls, value: dict[str, object]) -> dict[str, object]:
        """Require a JSON object as the raw DSL body."""

        if not value:
            raise ValueError("query must contain at least one DSL property")
        return value


class QueryResponse(BaseModel):
    index: str
    total: int
    took: int | None = None
    hits: list[dict[str, object]]
    aggregations: dict[str, object] | None = None
