"""Create PostgreSQL tables for local development."""

import asyncio

from app.database.base import Base
import app.database.models  # noqa: F401
from app.database.session import engine


async def main() -> None:
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
