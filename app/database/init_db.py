
import asyncio

from app.database.session import engine
from app.models import Base


async def init_database():
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    print("Database tables created successfully.")
    print("Tables:", list(Base.metadata.tables.keys()))

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(init_database())
