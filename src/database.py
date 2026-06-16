# src/database.py
import asyncpg
from typing import Optional
from src.config import settings

class DatabaseManager:
    def __init__(self):
        self.pool: Optional[asyncpg.Pool] = None

    async def connect(self):
        """Initializes a clean, reusable connection pool."""
        if not self.pool:
            self.pool = await asyncpg.create_pool(
                settings.DATABASE_URL,
                min_size=2,
                max_size=10
            )
            print("Production connection pool established successfully.")

    async def disconnect(self):
        """Tears down the pool cleanly when the server shuts down."""
        if self.pool:
            await self.pool.close()
            print("Database connection pool closed cleanly.")

db = DatabaseManager()