"""Settings service seam."""

from app.schemas.settings import SettingsResponse, SettingsUpdateRequest


class SettingsService:
    """Owns future settings persistence; no database is used in this sprint."""

    async def get_settings(self) -> SettingsResponse:
        """Return UI-safe defaults."""

        return SettingsResponse()

    async def update_settings(self, payload: SettingsUpdateRequest) -> SettingsResponse:
        """Validate and echo the requested settings without persisting them."""

        return SettingsResponse(**payload.model_dump())
