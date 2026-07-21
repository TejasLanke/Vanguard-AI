"""Short-term in-memory conversation context."""

from dataclasses import dataclass, field
from collections import deque
from uuid import uuid4


@dataclass
class Conversation:
    """Bounded context for one active investigation."""

    conversation_id: str
    messages: deque[dict[str, str]] = field(default_factory=lambda: deque(maxlen=12))


class ContextManager:
    """Store short-term user/model turns without persistence."""

    def __init__(self) -> None:
        self._conversations: dict[str, Conversation] = {}

    def get_or_create(self, conversation_id: str | None) -> Conversation:
        """Return an existing conversation or create a new one."""

        identifier = conversation_id or str(uuid4())
        conversation = self._conversations.get(identifier)
        if conversation is None:
            conversation = Conversation(conversation_id=identifier)
            self._conversations[identifier] = conversation
        return conversation

    def contents_for(self, conversation: Conversation, message: str) -> list[dict[str, str]]:
        """Build provider-neutral contents for the current turn."""

        return [*conversation.messages, {"role": "user", "content": message}]

    def record(self, conversation: Conversation, message: str, answer: str) -> None:
        """Record only safe conversational text, never raw event payloads."""

        conversation.messages.append({"role": "user", "content": message})
        conversation.messages.append({"role": "model", "content": answer})

    def restore(self, conversation_id: str, messages: list[dict[str, str]]) -> None:
        """Restore persisted safe text before resuming an investigation."""

        conversation = self._conversations.get(conversation_id)
        if conversation is None:
            conversation = Conversation(conversation_id=conversation_id)
            self._conversations[conversation_id] = conversation
        if not conversation.messages:
            conversation.messages.extend(messages[-12:])

    def forget(self, conversation_id: str) -> None:
        """Permanently discard a deleted investigation's in-memory context."""

        self._conversations.pop(conversation_id, None)
