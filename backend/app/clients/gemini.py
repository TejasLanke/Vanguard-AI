"""Provider-specific Gemini transport."""

from collections.abc import Sequence
from typing import cast

from google import genai
from google.genai import types

from app.clients.base import BaseExternalClient, ClientConfig
from app.core.exceptions import ExternalAPIException


class GeminiClient(BaseExternalClient):
    """Thin Gemini SDK adapter used by the provider-agnostic agent."""

    def __init__(
        self,
        api_key: str | None,
        model_name: str,
        temperature: float,
        max_output_tokens: int,
        timeout: float,
    ) -> None:
        super().__init__(ClientConfig(base_url="gemini://api", timeout=timeout, headers={}))
        if not api_key:
            raise ExternalAPIException(
                "Gemini API key is not configured in the app settings.",
                code="configuration_error",
                status_code=500,
            )
        self.client = genai.Client(api_key=api_key)
        self.model_name = model_name
        self.temperature = temperature
        self.max_output_tokens = max_output_tokens

    async def generate(
        self,
        contents: Sequence[types.Content | str],
        system_instruction: str,
        tool_declarations: list[dict[str, object]],
    ) -> types.GenerateContentResponse:
        """Generate one model turn with the supplied function declarations."""

        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=self.temperature,
            max_output_tokens=self.max_output_tokens,
            tools=[{"function_declarations": tool_declarations}],
        )
        try:
            return await self.client.aio.models.generate_content(
                model=self.model_name, contents=list(contents), config=config
            )
        except Exception as exc:
            self.logger.exception("gemini_request_failed", extra={"model": self.model_name})
            raise ExternalAPIException(
                "Gemini request failed.", code="gemini_error", status_code=502
            ) from exc

    async def generate_text(self, prompt: str, system_instruction: str) -> str:
        """Generate a text-only response without exposing investigation tools."""

        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=self.temperature,
            max_output_tokens=self.max_output_tokens,
        )
        try:
            response = await self.client.aio.models.generate_content(
                model=self.model_name,
                contents=[prompt],
                config=config,
            )
        except Exception as exc:
            self.logger.exception("gemini_report_request_failed", extra={"model": self.model_name})
            raise ExternalAPIException(
                "Gemini request failed.", code="gemini_error", status_code=502
            ) from exc
        return response.text or ""

    @staticmethod
    def function_calls(response: types.GenerateContentResponse) -> list[types.FunctionCall]:
        """Extract function calls without depending on provider-specific orchestration."""

        return cast(list[types.FunctionCall], getattr(response, "function_calls", None) or [])
