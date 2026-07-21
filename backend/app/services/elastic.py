"""Elasticsearch integration service."""

from typing import cast

from app.clients.elastic import ElasticClient
from app.schemas.elastic import (
    ConnectionTestResponse,
    ElasticClusterResponse,
    ElasticHealthResponse,
    ElasticIndex,
    ElasticIndicesResponse,
)
from app.schemas.query import QueryRequest, QueryResponse
from app.core.exceptions import ExternalAPIException


class ElasticService:
    """Coordinates Elasticsearch calls while keeping routers transport-agnostic."""

    def __init__(self, client: ElasticClient) -> None:
        self.client = client

    async def health(self) -> ElasticHealthResponse:
        """Return normalized cluster health."""

        payload = await self.client.health()
        return ElasticHealthResponse(
            status=str(payload.get("status", "unknown")),
            cluster_name=cast(str | None, payload.get("cluster_name")),
            number_of_nodes=cast(int | None, payload.get("number_of_nodes")),
            timed_out=cast(bool | None, payload.get("timed_out")),
            endpoint=self.client.endpoint,
        )

    async def test_connection(self) -> ConnectionTestResponse:
        """Perform a reusable connectivity test with user-safe status text."""

        try:
            await self.client.connect()
        except ExternalAPIException as exc:
            status_by_code = {
                "external_authentication_failed": "Authentication Failed",
                "external_timeout": "Timeout",
                "external_unreachable": "Server Unreachable",
                "external_ssl_error": "SSL Error",
            }
            return ConnectionTestResponse(
                status=status_by_code.get(exc.code, "Server Unreachable"),
                message=exc.message,
                endpoint=self.client.endpoint,
            )
        return ConnectionTestResponse(
            status="Connected",
            message="Elasticsearch connection is healthy.",
            endpoint=self.client.endpoint,
        )

    async def cluster(self) -> ElasticClusterResponse:
        """Return normalized cluster metadata."""

        payload = await self.client.cluster_info()
        version = payload.get("version")
        version_data = version if isinstance(version, dict) else {}
        return ElasticClusterResponse(
            cluster_name=cast(str | None, payload.get("cluster_name")),
            cluster_uuid=cast(str | None, payload.get("cluster_uuid")),
            version=cast(str | None, version_data.get("number")),
            tagline=cast(str | None, payload.get("tagline")),
        )

    async def indices(self) -> ElasticIndicesResponse:
        """Return normalized index metadata."""

        rows = await self.client.list_indices()
        return ElasticIndicesResponse(
            indices=[ElasticIndex.model_validate(self._normalize_index(row)) for row in rows]
        )

    @staticmethod
    def _normalize_index(row: dict[str, object]) -> dict[str, object]:
        """Convert cat-indices dotted keys into response field names."""

        return {
            "index": row.get("index", ""),
            "health": row.get("health"),
            "status": row.get("status"),
            "docs_count": row.get("docs.count"),
            "store_size": row.get("store.size"),
        }

    async def prepare_query(self, payload: QueryRequest) -> QueryResponse:
        """Execute raw DSL without modifying or summarizing it."""

        result = await self.client.search(payload.index, payload.query)
        hits_container = result.get("hits", {})
        hits_data = hits_container if isinstance(hits_container, dict) else {}
        raw_hits = hits_data.get("hits", [])
        raw_total = hits_data.get("total", 0)
        total = (
            raw_total
            if isinstance(raw_total, int)
            else int(raw_total.get("value", 0))
            if isinstance(raw_total, dict)
            else 0
        )
        hits = (
            [item for item in raw_hits if isinstance(item, dict)]
            if isinstance(raw_hits, list)
            else []
        )
        aggregations = result.get("aggregations")
        return QueryResponse(
            index=payload.index,
            total=total,
            took=cast(int | None, result.get("took")),
            hits=hits,
            aggregations=cast(dict[str, object] | None, aggregations)
            if isinstance(aggregations, dict)
            else None,
        )

    async def execute_query(self, payload: QueryRequest) -> QueryResponse:
        """Provider-neutral alias used by the investigation tool registry."""

        return await self.prepare_query(payload)
