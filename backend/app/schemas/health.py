"""System status contracts."""

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    environment: str


class VersionResponse(BaseModel):
    version: str
