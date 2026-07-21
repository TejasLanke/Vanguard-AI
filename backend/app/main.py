"""FastAPI application factory and process entry point."""

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import register_routes
from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging, get_logger
from app.middleware.request_context import RequestContextMiddleware
from app.services.schema import SchemaCache
from app.ai.context import ContextManager


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Configure process-level infrastructure without opening external connections."""

    settings = get_settings()
    configure_logging(settings.log_level)
    get_logger(__name__).info("application_started", extra={"environment": settings.environment})
    yield
    get_logger(__name__).info("application_stopped")


def create_app() -> FastAPI:
    """Build a configured FastAPI application."""

    settings = get_settings()
    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="API foundation for conversational SIEM investigations.",
        lifespan=lifespan,
    )
    application.state.schema_cache = SchemaCache()
    application.state.context_manager = ContextManager()
    application.add_middleware(RequestContextMiddleware)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )
    register_routes(application)
    register_exception_handlers(application)
    return application


app = create_app()
