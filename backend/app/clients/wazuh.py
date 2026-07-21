"""Wazuh client seam."""

import httpx

from app.clients.base import BaseExternalClient, ClientConfig


class WazuhClient(BaseExternalClient):
    """Prepared for future Wazuh REST integration."""

    def __init__(self, url: str | None, username: str | None, password: str | None, timeout: float) -> None:
        auth = httpx.BasicAuth(username, password) if username and password else None
        super().__init__(ClientConfig(base_url=url, timeout=timeout, headers={}, auth=auth))
