"""Create PostgreSQL tables for local development."""

import asyncio

from sqlalchemy import text

from app.database.base import Base
import app.database.models  # noqa: F401
from app.database.session import engine


async def main() -> None:
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
        # `create_all` does not alter existing tables. Keep the local bootstrap
        # script idempotent for users upgrading from the Sprint 6 schema.
        await connection.execute(
            text("ALTER TABLE user_settings ADD COLUMN IF NOT EXISTS display_name varchar(120)")
        )
        await connection.execute(
            text(
                "ALTER TABLE user_settings "
                "ADD COLUMN IF NOT EXISTS gemini_api_key_ciphertext varchar(1024)"
            )
        )
        await connection.execute(
            text(
                "ALTER TABLE user_settings ADD COLUMN IF NOT EXISTS "
                "default_connection_id uuid REFERENCES saved_connections(id) ON DELETE SET NULL"
            )
        )
        await connection.execute(
            text(
                "ALTER TABLE user_settings ADD COLUMN IF NOT EXISTS "
                "max_output_tokens integer NOT NULL DEFAULT 2048"
            )
        )
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
