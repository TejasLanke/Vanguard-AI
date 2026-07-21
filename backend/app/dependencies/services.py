"""Request-scoped service dependency providers."""

from collections.abc import Generator

from app.clients.elastic import ElasticClient
from app.clients.gemini import GeminiClient
from app.clients.wazuh import WazuhClient
from app.core.config import get_settings
from app.services.chat import ChatService
from app.services.elastic import ElasticService
from app.services.report import ReportService
from app.services.schema import SchemaService
from app.services.settings import SettingsService


def get_chat_service() -> Generator[ChatService, None, None]:
    """Provide a replaceable chat service per request."""

    yield ChatService()


def get_elastic_service() -> Generator[ElasticService, None, None]:
    """Provide the Elastic service boundary per request."""

    settings = get_settings()
    _ = ElasticClient(settings.elastic_url, settings.elastic_username, settings.elastic_password, settings.elastic_api_key, settings.request_timeout)
    yield ElasticService()


def get_schema_service() -> Generator[SchemaService, None, None]:
    """Provide a replaceable schema service per request."""

    yield SchemaService()


def get_report_service() -> Generator[ReportService, None, None]:
    """Provide a replaceable report service per request."""

    yield ReportService()


def get_settings_service() -> Generator[SettingsService, None, None]:
    """Provide a replaceable settings service per request."""

    yield SettingsService()


def get_gemini_client() -> GeminiClient:
    """Build a configured Gemini seam without making a network call."""

    settings = get_settings()
    return GeminiClient(settings.gemini_api_key, settings.request_timeout)


def get_wazuh_client() -> WazuhClient:
    """Build a configured Wazuh seam without making a network call."""

    settings = get_settings()
    return WazuhClient(settings.wazuh_url, settings.wazuh_username, settings.wazuh_password, settings.request_timeout)
