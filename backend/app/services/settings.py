"""Persistent user settings service."""

from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.settings import SettingsResponse, SettingsUpdateRequest
from app.database.repositories import SettingsRepository


class PersistentSettingsService:
    def __init__(self, db: AsyncSession, user_id: UUID) -> None:
        self.db = db
        self.repository = SettingsRepository(db)
        self.user_id = user_id

    async def get_settings(self) -> SettingsResponse:
        value = await self.repository.get(self.user_id)
        return (
            SettingsResponse(**(value.__dict__ if value else {}), status="persisted")
            if value
            else SettingsResponse(status="persisted")
        )

    async def update_settings(self, payload: SettingsUpdateRequest) -> SettingsResponse:
        value = await self.repository.upsert(self.user_id, payload.model_dump(exclude_none=True))
        await self.db.commit()
        return SettingsResponse(
            default_connection=value.default_connection,
            dark_mode=value.dark_mode,
            timezone=value.timezone,
            model_name=value.model_name,
            temperature=value.temperature,
            status="persisted",
        )
