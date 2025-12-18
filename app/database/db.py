import asyncpg

from app.config import settings
from app.logger.logging_config import logger


class Database:
    def __init__(self):
        self.pool: asyncpg.Pool | None = None

    async def connect(self):
        logger.error("DB CONNECT CALLED")
        self.pool = await asyncpg.create_pool(
            dsn=settings.database_url,
            min_size=1,
            max_size=5,
        )

    async def close(self):
        if self.pool:
            await self.pool.close()

    async def fetchval(self, query: str):
        if self.pool is None:
            raise RuntimeError("DB pool is not initialized")

        async with self.pool.acquire() as conn:
            return await conn.fetchval(query)


db = Database()
