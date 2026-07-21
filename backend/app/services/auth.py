"""Authentication application service."""

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.models import AuthResponse, LoginRequest, RegisterRequest, UserResponse
from app.auth.security import create_access_token, hash_password, verify_password
from app.core.exceptions import ValidationException
from app.database.repositories import UserRepository


class AuthService:
    def __init__(self, db: AsyncSession) -> None:
        self.users = UserRepository(db)
        self.db = db

    async def register(self, payload: RegisterRequest) -> AuthResponse:
        if await self.users.by_email(str(payload.email)):
            raise ValidationException("An account with this email already exists.")
        try:
            user = await self.users.create(str(payload.email), hash_password(payload.password))
            await self.db.commit()
        except IntegrityError:
            await self.db.rollback()
            raise ValidationException("An account with this email already exists.") from None
        return self._response(user)

    async def login(self, payload: LoginRequest) -> AuthResponse:
        user = await self.users.by_email(str(payload.email))
        if user is None or not verify_password(payload.password, user.password_hash):
            raise ValidationException("Email or password is incorrect.")
        return self._response(user)

    async def change_password(self, user_id, current_password: str, new_password: str) -> None:
        user = await self.users.by_id(user_id)
        if user is None or not verify_password(current_password, user.password_hash):
            raise ValidationException("Your current password is incorrect.")
        user.password_hash = hash_password(new_password)
        await self.db.commit()

    @staticmethod
    def _response(user) -> AuthResponse:
        return AuthResponse(
            access_token=create_access_token(user.id, user.role),
            user=UserResponse(id=str(user.id), email=user.email, role=user.role),
        )
