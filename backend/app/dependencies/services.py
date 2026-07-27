"""Request-scoped service dependency providers."""

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.agent import GeminiAgent
from app.ai.orchestrator import ConversationOrchestrator
from app.ai.tools import ToolRegistry
from app.auth.dependencies import get_current_user
from app.charts.builders import ChartBuilder
from app.clients.elastic import ElasticClient
from app.clients.gemini import GeminiClient
from app.core.config import get_settings
from app.core.exceptions import ConfigurationException
from app.core.secrets import decrypt_secret
from app.database.models import User
from app.database.repositories import SettingsRepository
from app.database.session import get_db
from app.reports.exporter import ReportExporter
from app.reports.generator import ReportGenerator
from app.services.chat import ChatService
from app.services.connections import ConnectionService
from app.services.elastic import ElasticService
from app.services.persistent_session import PersistentSessionService
from app.services.report import ReportService
from app.services.schema import SchemaService
from app.services.settings import PersistentSettingsService


async def get_active_siem_client(db: AsyncSession, user: User) -> ElasticClient:
    """Build a SIEM client only from the authenticated user's saved connection."""

    settings = get_settings()
    user_settings = await SettingsRepository(db).get(user.id)
    if user_settings is None or user_settings.default_connection_id is None:
        raise ConfigurationException("Configure and activate a SIEM connection in the app settings.")
    saved = await ConnectionService(db).resolve_by_id(user.id, user_settings.default_connection_id)
    return ElasticClient(
        saved["url"],
        saved["username"],
        saved["password"],
        saved["api_key"],
        settings.request_timeout,
        saved["verify_ssl"],
    )


async def get_elastic_service(
    db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)
) -> ElasticService:
    """Provide the active account SIEM service per request."""

    return ElasticService(await get_active_siem_client(db, user))


def get_query_elastic_service() -> ElasticService:
    """Keep validation-only raw-query contracts independent of any environment setup."""

    settings = get_settings()
    return ElasticService(
        ElasticClient(None, None, None, None, settings.request_timeout, settings.verify_ssl)
    )


async def get_schema_service(
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> SchemaService:
    """Provide a schema service for the active account SIEM connection."""

    return SchemaService(await get_active_siem_client(db, user), request.app.state.schema_cache)


async def get_chat_service(
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ChatService:
    """Provide the provider-agnostic agent facade per request."""

    settings = get_settings()
    user_settings = await SettingsRepository(db).get(user.id)
    if user_settings is None or user_settings.default_connection_id is None:
        raise ConfigurationException("Configure and activate a SIEM connection in the app settings.")
    if not user_settings.gemini_api_key_ciphertext:
        raise ConfigurationException("Configure a Gemini API key in the app settings.")
    client = await get_active_siem_client(db, user)
    gemini_client = GeminiClient(
        decrypt_secret(user_settings.gemini_api_key_ciphertext),
        user_settings.model_name or "gemini-3.5-flash",
        user_settings.temperature if user_settings.temperature is not None else 0.1,
        user_settings.max_output_tokens,
        settings.request_timeout,
    )
    registry = ToolRegistry(ElasticService(client), SchemaService(client, request.app.state.schema_cache))
    agent = GeminiAgent(gemini_client, registry)
    context = request.app.state.context_manager
    return ChatService(
        ConversationOrchestrator(agent, context), PersistentSessionService(db, user.id), ChartBuilder()
    )


async def get_report_service(
    db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)
) -> ReportService:
    """Provide report dependencies backed by PostgreSQL repositories."""

    settings = get_settings()
    user_settings = await SettingsRepository(db).get(user.id)
    if user_settings is None or not user_settings.gemini_api_key_ciphertext:
        raise ConfigurationException("Configure a Gemini API key in the app settings.")
    gemini_client = GeminiClient(
        decrypt_secret(user_settings.gemini_api_key_ciphertext),
        user_settings.model_name or "gemini-3.5-flash",
        user_settings.temperature if user_settings.temperature is not None else 0.1,
        user_settings.max_output_tokens,
        settings.request_timeout,
    )
    return ReportService(db, user.id, ReportGenerator(ChartBuilder(), gemini_client), ReportExporter())


def get_settings_service(
    db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)
) -> PersistentSettingsService:
    """Provide user-owned persisted settings."""

    return PersistentSettingsService(db, user.id)
