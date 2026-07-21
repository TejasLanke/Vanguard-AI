"""Provider-agnostic agent orchestration protocol and Gemini implementation."""

from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Protocol

from google.genai import types

from app.ai.models import AgentAnswer, ToolExecution
from app.ai.prompts import build_system_prompt
from app.ai.tools import ToolRegistry
from app.clients.gemini import GeminiClient


class AgentProvider(Protocol):
    """Minimal provider contract that a future OpenAI adapter can implement."""

    async def generate(
        self,
        contents: Sequence[types.Content | str],
        system_instruction: str,
        tool_declarations: list[dict[str, object]],
    ) -> types.GenerateContentResponse: ...


class GeminiAgent:
    """Gemini-backed agent that can only act through the ToolRegistry."""

    def __init__(self, provider: GeminiClient, tools: ToolRegistry) -> None:
        self.provider = provider
        self.tools = tools

    async def answer(self, contents: list[dict[str, str]]) -> AgentAnswer:
        """Run bounded function calling until Gemini returns a final answer."""

        provider_contents: list[types.Content | str] = [
            types.Content(role=item["role"], parts=[types.Part.from_text(text=item["content"])])
            for item in contents
        ]
        used_tools: list[str] = []
        tool_results: list[ToolExecution] = []
        for _ in range(5):
            response = await self.provider.generate(
                provider_contents, build_system_prompt(), self.tools.declarations()
            )
            calls = self.provider.function_calls(response)
            if not calls:
                return AgentAnswer(
                    summary=response.text or "No answer was returned.",
                    tools_used=used_tools,
                    tool_results=tool_results,
                )
            if response.candidates:
                provider_contents.append(response.candidates[0].content)
            response_parts: list[types.Part] = []
            for call in calls:
                name = call.name or "unknown"
                used_tools.append(name)
                result = await self.tools.execute(name, dict(call.args or {}))
                tool_results.append(
                    ToolExecution(
                        name=name,
                        arguments=dict(call.args or {}),
                        result=result,
                        created_at=datetime.now(UTC),
                    )
                )
                response_parts.append(
                    types.Part.from_function_response(
                        name=name, response={"result": result}, id=call.id
                    )
                )
            provider_contents.append(types.Content(role="user", parts=response_parts))
        return AgentAnswer(
            summary="The investigation required more tool steps than the agent allows. Please narrow the request.",
            tools_used=used_tools,
            tool_results=tool_results,
        )
