"""Shared configuration for future HTTP clients."""

from dataclasses import dataclass

import httpx


@dataclass(frozen=True)
class ClientConfig:
    """Connection settings passed into an external client."""

    base_url: str | None
    timeout: float
    headers: dict[str, str]
    auth: httpx.BasicAuth | None = None


class BaseExternalClient:
    """Base class that owns no network connection until a future sprint enables one."""

    def __init__(self, config: ClientConfig) -> None:
        self.config = config

    async def request(self, method: str, path: str, **kwargs: object) -> None:
        """Placeholder request method; intentionally performs no API call."""

        raise NotImplementedError(f"External request not implemented: {method} {path}")
