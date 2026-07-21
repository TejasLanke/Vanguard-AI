"""Saved connection service with encrypted secret storage."""

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.secrets import decrypt_secret, encrypt_secret
from app.core.exceptions import NotFoundException
from app.database.repositories import ConnectionRepository
from app.schemas.connections import SavedConnectionRequest, SavedConnectionResponse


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
        values = {
            "name": payload.name,
            "connection_type": payload.connection_type,
            "url": payload.url,
            "username": payload.username,
            "password_ciphertext": encrypt_secret(payload.password) if payload.password else None,
            "api_key_ciphertext": encrypt_secret(payload.api_key) if payload.api_key else None,
            "verify_ssl": payload.verify_ssl,
        }
        connection = await self.repository.create(user_id, values)
        await self.db.commit()
        return SavedConnectionResponse.model_validate(connection, from_attributes=True)

    async def update(
        self, user_id: UUID, connection_id: UUID, payload: SavedConnectionRequest
    ) -> SavedConnectionResponse:
        connection = await self.repository.by_id(user_id, connection_id)
        if connection is None:
            raise NotFoundException("The SIEM connection was not found.")
        connection.name = payload.name
        connection.connection_type = payload.connection_type
        connection.url = payload.url
        connection.username = payload.username
        connection.verify_ssl = payload.verify_ssl
        if payload.password:
            connection.password_ciphertext = encrypt_secret(payload.password)
            connection.api_key_ciphertext = None
        if payload.api_key:
            connection.api_key_ciphertext = encrypt_secret(payload.api_key)
            connection.password_ciphertext = None
        await self.db.commit()
        return SavedConnectionResponse.model_validate(connection, from_attributes=True)

    async def resolve_by_id(self, user_id: UUID, connection_id: UUID):
        connection = await self.repository.by_id(user_id, connection_id)
        if connection is None:
            raise NotFoundException("The SIEM connection was not found.")
        return self._resolve(connection)

    async def resolve_latest(self, user_id: UUID, connection_type: str):
        """Return a decrypted saved connection for server-side use only."""

        connection = await self.repository.latest_by_type(user_id, connection_type)
        if connection is None:
            return None
        return self._resolve(connection)

    @staticmethod
    def _resolve(connection):
        return {
            "url": connection.url,
            "username": connection.username,
            "password": decrypt_secret(connection.password_ciphertext),
            "api_key": decrypt_secret(connection.api_key_ciphertext),
            "verify_ssl": connection.verify_ssl,
        }
