"""UI-safe settings contracts."""

from uuid import UUID

from pydantic import BaseModel, Field


class SettingsUpdateRequest(BaseModel):
    default_connection: str = Field(default="elastic", pattern="^(elastic|wazuh)$")
    default_connection_id: UUID | None = None
    dark_mode: bool = False
    timezone: str = Field(default="UTC", min_length=1, max_length=64)
    model_name: str | None = Field(default=None, max_length=128)
    temperature: float | None = Field(default=None, ge=0, le=2)
    max_output_tokens: int = Field(default=2048, ge=256, le=8192)


class SettingsResponse(SettingsUpdateRequest):
    display_name: str | None = None
    has_gemini_api_key: bool = False
    status: str = "persisted"


class ProfileUpdateRequest(BaseModel):
    display_name: str = Field(min_length=1, max_length=120)


class ProfileResponse(BaseModel):
    email: str
    role: str
    display_name: str | None = None


class GeminiSettingsUpdateRequest(BaseModel):
    gemini_api_key: str | None = Field(default=None, min_length=1, max_length=2048)
    model_name: str | None = Field(default=None, max_length=128)
    temperature: float | None = Field(default=None, ge=0, le=2)
    max_output_tokens: int | None = Field(default=None, ge=256, le=8192)
