"""Saved SIEM connection contracts that never expose secrets."""

from uuid import UUID

from pydantic import BaseModel, Field


class SavedConnectionRequest(BaseModel):
    name: str = Field(min_length=1, max_length=64)
    connection_type: str = Field(pattern="^(elastic|wazuh)$")
    url: str = Field(min_length=8, max_length=512)
    username: str | None = Field(default=None, max_length=320)
    password: str | None = Field(default=None, max_length=512)
    api_key: str | None = Field(default=None, max_length=2048)
    verify_ssl: bool = True


class SavedConnectionResponse(BaseModel):
    id: UUID
    name: str
    connection_type: str
    url: str
    username: str | None
    verify_ssl: bool
