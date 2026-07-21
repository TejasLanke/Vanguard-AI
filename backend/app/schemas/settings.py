"""UI-safe settings contracts."""

from pydantic import BaseModel, Field


class SettingsUpdateRequest(BaseModel):
    default_connection: str = Field(default="elastic", pattern="^(elastic|wazuh)$")
    dark_mode: bool = False
    timezone: str = Field(default="UTC", min_length=1, max_length=64)


class SettingsResponse(SettingsUpdateRequest):
    status: str = "not_persisted"
