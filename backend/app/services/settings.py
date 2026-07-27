"""Persistent user settings service."""

from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.secrets import encrypt_secret
from app.database.repositories import SettingsRepository, UserRepository
from app.schemas.settings import (
    GeminiSettingsUpdateRequest,
    ProfileResponse,
    ProfileUpdateRequest,
    SettingsResponse,
    SettingsUpdateRequest,
)


class PersistentSettingsService:
    def __init__(self, db: AsyncSession, user_id: UUID) -> None:
        self.db = db
        self.repository = SettingsRepository(db)
        self.user_id = user_id

    async def get_settings(self) -> SettingsResponse:
        value = await self.repository.get(self.user_id)
        return self._to_response(value)

    async def update_settings(self, payload: SettingsUpdateRequest) -> SettingsResponse:
        value = await self.repository.upsert(self.user_id, payload.model_dump(exclude_none=True))
        await self.db.commit()
        return self._to_response(value)

    async def update_gemini_settings(
        self, payload: GeminiSettingsUpdateRequest
    ) -> SettingsResponse:
        values = payload.model_dump(exclude_none=True, exclude={"gemini_api_key"})
        if payload.gemini_api_key:
            values["gemini_api_key_ciphertext"] = encrypt_secret(payload.gemini_api_key)
        value = await self.repository.upsert(self.user_id, values)
        await self.db.commit()
        return self._to_response(value)

    async def get_profile(self) -> ProfileResponse:
        user = await UserRepository(self.db).by_id(self.user_id)
        settings = await self.repository.get(self.user_id)
        return ProfileResponse(
            email=user.email if user else "",
            role=user.role if user else "authenticated",
            display_name=settings.display_name if settings else None,
        )

    async def update_profile(self, payload: ProfileUpdateRequest) -> ProfileResponse:
        settings = await self.repository.upsert(self.user_id, {"display_name": payload.display_name})
        await self.db.commit()
        user = await UserRepository(self.db).by_id(self.user_id)
        return ProfileResponse(
            email=user.email if user else "",
            role=user.role if user else "authenticated",
            display_name=settings.display_name,
        )

    @staticmethod
    def _to_response(value) -> SettingsResponse:
        if value is None:
            return SettingsResponse(status="persisted")
        return SettingsResponse(
            default_connection=value.default_connection,
            default_connection_id=value.default_connection_id,
            dark_mode=value.dark_mode,
            timezone=value.timezone,
            model_name=value.model_name,
            temperature=value.temperature,
            max_output_tokens=value.max_output_tokens,
            display_name=value.display_name,
            has_gemini_api_key=bool(value.gemini_api_key_ciphertext),
            status="persisted",
        )
