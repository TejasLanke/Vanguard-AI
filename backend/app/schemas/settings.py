"""UI-safe settings contracts."""

from pydantic import BaseModel, Field


class SettingsUpdateRequest(BaseModel):
    default_connection: str = Field(default="elastic", pattern="^(elastic|wazuh)$")
    dark_mode: bool = False
    timezone: str = Field(default="UTC", min_length=1, max_length=64)
    model_name: str | None = Field(default=None, max_length=128)
    temperature: float | None = Field(default=None, ge=0, le=2)


class SettingsResponse(SettingsUpdateRequest):
    status: str = "persisted"
