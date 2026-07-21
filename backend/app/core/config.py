"""Environment-backed application settings."""

from functools import lru_cache
import json
from typing import Annotated

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration; integrations are intentionally not initialized here."""

    app_name: str = Field(default="Vanguard AI API", validation_alias="APP_NAME")
    app_version: str = Field(default="0.1.0", validation_alias="APP_VERSION")
    environment: str = Field(default="development", validation_alias="ENVIRONMENT")
    log_level: str = Field(default="INFO", validation_alias="LOG_LEVEL")
    gemini_api_key: str | None = Field(default=None, validation_alias="GEMINI_API_KEY")
    model_name: str = Field(default="gemini-3.5-flash", validation_alias="MODEL_NAME")
    temperature: float = Field(default=0.1, ge=0, le=2, validation_alias="TEMPERATURE")
    max_output_tokens: int = Field(
        default=2048, gt=0, le=8192, validation_alias="MAX_OUTPUT_TOKENS"
    )
    elastic_url: str | None = Field(default=None, validation_alias="ELASTIC_URL")
    elastic_username: str | None = Field(default=None, validation_alias="ELASTIC_USERNAME")
    elastic_password: str | None = Field(default=None, validation_alias="ELASTIC_PASSWORD")
    elastic_api_key: str | None = Field(default=None, validation_alias="ELASTIC_API_KEY")
    wazuh_url: str | None = Field(default=None, validation_alias="WAZUH_URL")
    wazuh_username: str | None = Field(default=None, validation_alias="WAZUH_USERNAME")
    wazuh_password: str | None = Field(default=None, validation_alias="WAZUH_PASSWORD")
    request_timeout: float = Field(default=10.0, gt=0, validation_alias="REQUEST_TIMEOUT")
    verify_ssl: bool = Field(default=True, validation_alias="VERIFY_SSL")
    cors_origins: Annotated[list[str], NoDecode] = Field(
        default=["http://localhost:3000"], validation_alias="CORS_ORIGINS"
    )
    database_url: str = Field(
        default="postgresql+asyncpg://vanguard:vanguard@localhost:5432/vanguard",
        validation_alias="DATABASE_URL",
    )
    jwt_secret: str = Field(
        default="change-this-development-secret-please-replace",
        validation_alias="JWT_SECRET",
        min_length=32,
    )
    jwt_algorithm: str = Field(default="HS256", validation_alias="JWT_ALGORITHM")
    access_token_minutes: int = Field(default=720, gt=0, validation_alias="ACCESS_TOKEN_MINUTES")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: object) -> object:
        """Accept a comma-separated environment variable or a native list."""

        if isinstance(value, str):
            if value.strip().startswith("["):
                return json.loads(value)
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value


@lru_cache
def get_settings() -> Settings:
    """Return the cached process configuration object."""

    return Settings()
