
import asyncio

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from app.config.settings import settings


async def check_database():
    engine = create_async_engine(
        settings.database_url,
        pool_pre_ping=True,
    )

    try:
        async with engine.connect() as connection:
            result = await connection.execute(
                text("SELECT current_database(), current_user")
            )
            database, user = result.one()

            print(f"Database connection successful: {database}")
            print(f"Connected user: {user}")

    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(check_database())
