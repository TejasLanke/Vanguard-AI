"""Tool registry that exposes backend services to the AI agent."""

import json
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from pydantic import BaseModel, Field

from app.schemas.query import QueryRequest
from app.services.elastic import ElasticService
from app.services.schema import SchemaService


class SearchEventsArguments(BaseModel):
    index: str = Field(min_length=1, max_length=255, pattern=r"^[A-Za-z0-9_.*,-]+$")
    query: dict[str, object] = Field(min_length=1)


class SchemaArguments(BaseModel):
    index: str = Field(min_length=1, max_length=255, pattern=r"^[A-Za-z0-9_.*,-]+$")
    refresh: bool = False


class IndexArguments(BaseModel):
    pass


@dataclass(frozen=True)
class ToolSpec:
    """Provider-neutral tool definition and async executor."""

    name: str
    description: str
    parameters: dict[str, object]
    execute: Callable[[dict[str, object]], Awaitable[dict[str, object]]]


class ToolRegistry:
    """Owns the only path from the agent to SIEM services."""

    def __init__(self, elastic_service: ElasticService, schema_service: SchemaService) -> None:
        self._tools = {
            "search_events": ToolSpec(
                "search_events",
                "Execute validated raw Elasticsearch DSL against a selected index.",
                SearchEventsArguments.model_json_schema(),
                self._search_events,
            ),
            "get_schema": ToolSpec(
                "get_schema",
                "Retrieve and flatten the real mappings for an index.",
                SchemaArguments.model_json_schema(),
                self._get_schema,
            ),
            "list_indices": ToolSpec(
                "list_indices",
                "List available Elasticsearch indices.",
                IndexArguments.model_json_schema(),
                self._list_indices,
            ),
            "cluster_health": ToolSpec(
                "cluster_health",
                "Check Elasticsearch cluster health.",
                IndexArguments.model_json_schema(),
                self._cluster_health,
            ),
            "test_connection": ToolSpec(
                "test_connection",
                "Test SIEM connectivity and authentication.",
                IndexArguments.model_json_schema(),
                self._test_connection,
            ),
        }
        self._elastic_service = elastic_service
        self._schema_service = schema_service

    def declarations(self) -> list[dict[str, object]]:
        """Return Gemini-compatible function declarations."""

        return [
            {
                "name": tool.name,
                "description": tool.description,
                "parameters": self._provider_schema(tool.parameters),
            }
            for tool in self._tools.values()
        ]

    @staticmethod
    def _provider_schema(schema: dict[str, object]) -> dict[str, object]:
        """Remove JSON Schema keywords unsupported by Gemini function declarations."""

        if isinstance(schema, dict):
            return {
                key: ToolRegistry._provider_schema(value)
                if isinstance(value, dict)
                else [
                    ToolRegistry._provider_schema(item) if isinstance(item, dict) else item
                    for item in value
                ]
                if isinstance(value, list)
                else value
                for key, value in schema.items()
                if key != "additionalProperties"
            }
        return schema

    def names(self) -> list[str]:
        """Return registered tool names."""

        return list(self._tools)

    async def execute(self, name: str, arguments: dict[str, object]) -> dict[str, object]:
        """Validate and execute a named tool, returning safe JSON."""

        tool = self._tools.get(name)
        if tool is None:
            return {"status": "error", "message": "Unknown tool."}
        try:
            return await tool.execute(arguments)
        except Exception as exc:
            return {"status": "error", "message": str(exc)}

    async def _search_events(self, arguments: dict[str, object]) -> dict[str, object]:
        payload = SearchEventsArguments.model_validate(arguments)
        result = await self._elastic_service.execute_query(
            QueryRequest(index=payload.index, query=payload.query)
        )
        return result.model_dump(mode="json")

    async def _get_schema(self, arguments: dict[str, object]) -> dict[str, object]:
        payload = SchemaArguments.model_validate(arguments)
        result = await self._schema_service.get_schema(payload.index, refresh=payload.refresh)
        return result.model_dump(mode="json")

    async def _list_indices(self, _: dict[str, object]) -> dict[str, object]:
        return (await self._elastic_service.indices()).model_dump(mode="json")

    async def _cluster_health(self, _: dict[str, object]) -> dict[str, object]:
        return (await self._elastic_service.health()).model_dump(mode="json")

    async def _test_connection(self, _: dict[str, object]) -> dict[str, object]:
        return (await self._elastic_service.test_connection()).model_dump(mode="json")


def tool_result_text(result: dict[str, object]) -> str:
    """Serialize tool output for provider handoff without exposing implementation details."""

    return json.dumps(result, separators=(",", ":"), default=str)
