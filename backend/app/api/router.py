"""Top-level API router composition."""

from fastapi import APIRouter

from app.api.routes import chat, health, query, report, schema, settings

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(chat.router, prefix="/api")
api_router.include_router(query.router, prefix="/api")
api_router.include_router(report.router, prefix="/api")
api_router.include_router(schema.router, prefix="/api")
api_router.include_router(settings.router, prefix="/api")
