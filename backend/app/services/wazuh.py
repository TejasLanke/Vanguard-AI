"""Wazuh service seam."""


class WazuhService:
    """Reserved for Wazuh-specific schema and alert operations."""

    async def health(self) -> str:
        """Return native Wazuh API status until alert management enters scope."""

        return "not_configured"
