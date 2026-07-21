"""Encryption helpers for user-supplied integration credentials."""

import base64
import hashlib

from cryptography.fernet import Fernet

from app.core.config import get_settings


def secret_cipher() -> Fernet:
    """Derive the application credential cipher from the server-side JWT secret."""

    return Fernet(
        base64.urlsafe_b64encode(hashlib.sha256(get_settings().jwt_secret.encode()).digest())
    )


def encrypt_secret(value: str) -> str:
    return secret_cipher().encrypt(value.encode()).decode()


def decrypt_secret(value: str | None) -> str | None:
    return secret_cipher().decrypt(value.encode()).decode() if value else None
