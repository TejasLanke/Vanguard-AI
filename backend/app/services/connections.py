"""Saved connection service with encrypted secret storage."""

import base64
import hashlib
from uuid import UUID

from cryptography.fernet import Fernet
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.database.repositories import ConnectionRepository
from app.schemas.connections import SavedConnectionRequest, SavedConnectionResponse


def _cipher() -> Fernet:
    return Fernet(
        base64.urlsafe_b64encode(hashlib.sha256(get_settings().jwt_secret.encode()).digest())
    )


class ConnectionService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repository = ConnectionRepository(db)

    async def list(self, user_id: UUID) -> list[SavedConnectionResponse]:
        return [
            SavedConnectionResponse.model_validate(item, from_attributes=True)
            for item in await self.repository.list(user_id)
        ]

    async def create(
        self, user_id: UUID, payload: SavedConnectionRequest
    ) -> SavedConnectionResponse:
        cipher = _cipher()
        values = {
            "name": payload.name,
            "connection_type": payload.connection_type,
            "url": payload.url,
            "username": payload.username,
            "password_ciphertext": cipher.encrypt(payload.password.encode()).decode()
            if payload.password
            else None,
            "api_key_ciphertext": cipher.encrypt(payload.api_key.encode()).decode()
            if payload.api_key
            else None,
            "verify_ssl": payload.verify_ssl,
        }
        connection = await self.repository.create(user_id, values)
        await self.db.commit()
        return SavedConnectionResponse.model_validate(connection, from_attributes=True)
