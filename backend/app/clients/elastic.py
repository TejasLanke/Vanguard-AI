"""Async Elasticsearch REST client."""

from typing import cast

import httpx

from app.clients.base import BaseExternalClient, ClientConfig


class ElasticClient(BaseExternalClient):
    """Read-only Elasticsearch REST client with shared transport behavior."""

    def __init__(
        self,
        url: str | None,
        username: str | None,
        password: str | None,
        api_key: str | None,
        timeout: float,
        verify_ssl: bool,
    ) -> None:
        headers = {"Authorization": f"ApiKey {api_key}"} if api_key else {}
        auth = httpx.BasicAuth(username, password) if username and password else None
        super().__init__(
            ClientConfig(
                base_url=url, timeout=timeout, headers=headers, auth=auth, verify_ssl=verify_ssl
            )
        )

    async def connect(self) -> dict[str, object]:
        """Test connectivity and return a normalized connection result."""

        return await self.ping()

    async def ping(self) -> dict[str, object]:
        """Call the Elasticsearch root endpoint."""

        return cast(dict[str, object], await self.request("GET", "/"))

    async def cluster_info(self) -> dict[str, object]:
        """Retrieve cluster metadata."""

        return cast(dict[str, object], await self.request("GET", "/"))

    async def list_indices(self) -> list[dict[str, object]]:
        """List indices using the compact cat-indices API."""

        payload = await self.request(
            "GET",
            "/_cat/indices",
            params={"format": "json", "h": "index,health,status,docs.count,store.size"},
        )
        indices = payload.get("indices", payload) if isinstance(payload, dict) else payload
        if not isinstance(indices, list):
            return []
        return [item for item in indices if isinstance(item, dict)]

    async def get_mapping(self, index: str) -> dict[str, object]:
        """Retrieve mappings for a specific index."""

        return cast(dict[str, object], await self.request("GET", f"/{index}/_mapping"))

    async def search(self, index: str, query: dict[str, object]) -> dict[str, object]:
        """Execute a caller-provided Elasticsearch DSL body."""

        return cast(dict[str, object], await self.request("POST", f"/{index}/_search", json=query))

    async def health(self) -> dict[str, object]:
        """Retrieve cluster health information."""

        return cast(dict[str, object], await self.request("GET", "/_cluster/health"))
