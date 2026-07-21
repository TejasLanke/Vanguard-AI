"""Conversation memory service seam."""


class MemoryService:
    """Reserved for short-term conversation context storage."""

    async def get_context(self, conversation_id: str) -> dict[str, object]:
        """Return no stored context until persistence is introduced."""

        return {"conversation_id": conversation_id, "filters": [], "time_ranges": [], "hosts": []}
