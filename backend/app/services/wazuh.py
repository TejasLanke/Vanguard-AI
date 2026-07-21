"""Wazuh service seam."""


class WazuhService:
    """Reserved for Wazuh-specific schema and alert operations."""

    async def health(self) -> str:
        """Return placeholder service state."""

        return "not_configured"
