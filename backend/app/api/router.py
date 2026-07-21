"""Top-level API router composition."""

from fastapi import APIRouter, FastAPI

from app.api.routes import (
    auth,
    chat,
    connections,
    elastic,
    health,
    query,
    report,
    schema,
    session,
    settings,
)

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(elastic.router)
api_router.include_router(chat.router, prefix="/api")
api_router.include_router(query.router, prefix="/api")
api_router.include_router(report.router, prefix="/api")
api_router.include_router(schema.router, prefix="/api")
api_router.include_router(settings.router, prefix="/api")
api_router.include_router(session.router, prefix="/api")
api_router.include_router(auth.router, prefix="/api")
api_router.include_router(connections.router, prefix="/api")


def register_routes(application: FastAPI) -> None:
    """Register concrete routers directly for FastAPI versions with deferred nesting."""

    application.include_router(health.router)
    application.include_router(elastic.router)
    application.include_router(chat.router, prefix="/api")
    application.include_router(query.router, prefix="/api")
    application.include_router(report.router, prefix="/api")
    application.include_router(schema.router, prefix="/api")
    application.include_router(settings.router, prefix="/api")
    application.include_router(session.router, prefix="/api")
    application.include_router(auth.router, prefix="/api")
    application.include_router(connections.router, prefix="/api")
