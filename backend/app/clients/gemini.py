"""Gemini client seam."""

from app.clients.base import BaseExternalClient, ClientConfig


class GeminiClient(BaseExternalClient):
    """Prepared for future Gemini API integration."""

    def __init__(self, api_key: str | None, timeout: float) -> None:
        super().__init__(ClientConfig(base_url=None, timeout=timeout, headers={"X-API-Key": api_key} if api_key else {}))
