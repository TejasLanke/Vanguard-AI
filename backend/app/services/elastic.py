"""Elastic query service seam."""

from app.schemas.query import QueryRequest, QueryResponse


class ElasticService:
    """Coordinates future query generation and Elastic client calls."""

    async def prepare_query(self, payload: QueryRequest) -> QueryResponse:
        """Return an explicit placeholder; no DSL is generated or executed."""

        return QueryResponse(status="not_implemented", connection=payload.connection, query_language="DSL")
