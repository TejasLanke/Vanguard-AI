"""Request-scoped service dependency providers."""

from collections.abc import Generator

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.agent import GeminiAgent
from app.ai.orchestrator import ConversationOrchestrator
from app.ai.tools import ToolRegistry
from app.clients.elastic import ElasticClient
from app.clients.gemini import GeminiClient
from app.clients.wazuh import WazuhClient
from app.core.config import get_settings
from app.core.secrets import decrypt_secret
from app.services.chat import ChatService
from app.services.elastic import ElasticService
from app.services.report import ReportService
from app.services.schema import SchemaService
from app.services.settings import PersistentSettingsService
from app.services.connections import ConnectionService
from app.database.repositories import SettingsRepository
from app.services.persistent_session import PersistentSessionService
from app.auth.dependencies import get_current_user
from app.database.models import User
from app.database.session import get_db
from app.charts.builders import ChartBuilder
from app.reports.exporter import ReportExporter
from app.reports.generator import ReportGenerator


def get_gemini_client() -> GeminiClient:
    """Build a configured Gemini client for the current request."""

    settings = get_settings()
    return GeminiClient(
        settings.gemini_api_key,
        settings.model_name,
        settings.temperature,
        settings.max_output_tokens,
        settings.request_timeout,
    )


def get_elastic_client() -> ElasticClient:
    """Build a configured Elasticsearch client for the current request."""

    settings = get_settings()
    return ElasticClient(
        settings.elastic_url,
        settings.elastic_username,
        settings.elastic_password,
        settings.elastic_api_key,
        settings.request_timeout,
        settings.verify_ssl,
    )


def get_elastic_service(
    client: ElasticClient = Depends(get_elastic_client),
) -> Generator[ElasticService, None, None]:
    """Provide the Elastic service boundary per request."""

    yield ElasticService(client)


def get_schema_service(
    request: Request, client: ElasticClient = Depends(get_elastic_client)
) -> Generator[SchemaService, None, None]:
    """Provide a replaceable schema service per request."""

    yield SchemaService(client, request.app.state.schema_cache)


async def get_chat_service(
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ChatService:
    """Provide the provider-agnostic agent facade per request."""

    settings = get_settings()
    user_settings = await SettingsRepository(db).get(user.id)
    connection_type = user_settings.default_connection if user_settings else "elastic"
    saved = (
        await ConnectionService(db).resolve_by_id(user.id, user_settings.default_connection_id)
        if user_settings and user_settings.default_connection_id
        else await ConnectionService(db).resolve_latest(user.id, connection_type)
    )
    client = ElasticClient(
        saved["url"] if saved else settings.elastic_url,
        saved["username"] if saved else settings.elastic_username,
        saved["password"] if saved else settings.elastic_password,
        saved["api_key"] if saved else settings.elastic_api_key,
        settings.request_timeout,
        saved["verify_ssl"] if saved else settings.verify_ssl,
    )
    gemini_client = GeminiClient(
        decrypt_secret(user_settings.gemini_api_key_ciphertext)
        if user_settings and user_settings.gemini_api_key_ciphertext
        else settings.gemini_api_key,
        user_settings.model_name if user_settings and user_settings.model_name else settings.model_name,
        user_settings.temperature
        if user_settings and user_settings.temperature is not None
        else settings.temperature,
        settings.max_output_tokens,
        settings.request_timeout,
    )
    registry = ToolRegistry(ElasticService(client), SchemaService(client, request.app.state.schema_cache))
    agent = GeminiAgent(gemini_client, registry)
    context = request.app.state.context_manager
    return ChatService(
        ConversationOrchestrator(agent, context), PersistentSessionService(db, user.id), ChartBuilder()
    )


def get_report_service(
    db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)
) -> Generator[ReportService, None, None]:
    """Provide report dependencies backed by PostgreSQL repositories."""

    yield ReportService(db, user.id, ReportGenerator(ChartBuilder()), ReportExporter())


def get_settings_service(
    db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)
) -> Generator[PersistentSettingsService, None, None]:
    """Provide user-owned persisted settings."""

    yield PersistentSettingsService(db, user.id)


def get_wazuh_client() -> WazuhClient:
    """Build a configured Wazuh seam without making a network call."""

    settings = get_settings()
    return WazuhClient(
        settings.wazuh_url,
        settings.wazuh_username,
        settings.wazuh_password,
        settings.request_timeout,
        settings.verify_ssl,
    )
