"""FastAPI application factory and process entry point."""

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging, get_logger
from app.middleware.request_context import RequestContextMiddleware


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
    application.add_middleware(RequestContextMiddleware)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "OPTIONS"],
        allow_headers=["*"],
    )
    application.include_router(api_router)
    register_exception_handlers(application)
    return application


app = create_app()
