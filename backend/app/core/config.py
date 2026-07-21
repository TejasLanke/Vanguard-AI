"""Environment-backed application settings."""

from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration; integrations are intentionally not initialized here."""

    app_name: str = Field(default="Vanguard AI API", validation_alias="APP_NAME")
    app_version: str = Field(default="0.1.0", validation_alias="APP_VERSION")
    environment: str = Field(default="development", validation_alias="ENVIRONMENT")
    log_level: str = Field(default="INFO", validation_alias="LOG_LEVEL")
    gemini_api_key: str | None = Field(default=None, validation_alias="GEMINI_API_KEY")
    elastic_url: str | None = Field(default=None, validation_alias="ELASTIC_URL")
    elastic_username: str | None = Field(default=None, validation_alias="ELASTIC_USERNAME")
    elastic_password: str | None = Field(default=None, validation_alias="ELASTIC_PASSWORD")
    elastic_api_key: str | None = Field(default=None, validation_alias="ELASTIC_API_KEY")
    wazuh_url: str | None = Field(default=None, validation_alias="WAZUH_URL")
    wazuh_username: str | None = Field(default=None, validation_alias="WAZUH_USERNAME")
    wazuh_password: str | None = Field(default=None, validation_alias="WAZUH_PASSWORD")
    request_timeout: float = Field(default=10.0, gt=0, validation_alias="REQUEST_TIMEOUT")
    cors_origins: list[str] = Field(default=["http://localhost:3000"], validation_alias="CORS_ORIGINS")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: object) -> object:
        """Accept a comma-separated environment variable or a native list."""

        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value


@lru_cache
def get_settings() -> Settings:
    """Return the cached process configuration object."""

    return Settings()
