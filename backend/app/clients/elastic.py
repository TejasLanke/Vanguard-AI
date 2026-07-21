"""Elasticsearch client seam."""

import httpx

from app.clients.base import BaseExternalClient, ClientConfig


class ElasticClient(BaseExternalClient):
    """Prepared for future read-only Elasticsearch REST integration."""

    def __init__(self, url: str | None, username: str | None, password: str | None, api_key: str | None, timeout: float) -> None:
        headers = {"Authorization": f"ApiKey {api_key}"} if api_key else {}
        auth = httpx.BasicAuth(username, password) if username and password else None
        super().__init__(ClientConfig(base_url=url, timeout=timeout, headers=headers, auth=auth))
