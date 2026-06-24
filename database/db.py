import sqlite3
import os
import asyncio
from typing import List, Tuple, Any

class DatabaseManager:
    """
    Abstracted database manager. 
    Currently configured for SQLite. To switch to PostgreSQL, 
    one would integrate `asyncpg` or an ORM like `SQLAlchemy` here, 
    but the method signatures will remain exactly the same.
    """
    def __init__(self, db_url: str):
        # Extract the path from the sqlite:/// URL or use default
        self.db_path = db_url.replace("sqlite:///", "") if db_url.startswith("sqlite:///") else "bot_database.db"
        # Ensure database directory exists if path is provided
        if os.path.dirname(self.db_path):
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            
        self._init_db()

    def _init_db(self):
        """Initialize the database schema."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS warnings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    guild_id INTEGER,
                    moderator_id INTEGER,
                    reason TEXT,
                    timestamp TEXT
                )
            ''')
            conn.commit()

    async def execute(self, query: str, params: tuple = ()) -> None:
        """Execute a write query asynchronously using a thread executor."""
        def _exec():
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(query, params)
                conn.commit()
        await asyncio.to_thread(_exec)

    async def fetchall(self, query: str, params: tuple = ()) -> List[Tuple[Any, ...]]:
        """Execute a read query asynchronously using a thread executor."""
        def _fetch():
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute(query, params)
                return cursor.fetchall()
        return await asyncio.to_thread(_fetch)

    # --- Domain Specific Methods ---

    async def add_warning(self, user_id: int, guild_id: int, moderator_id: int, reason: str, timestamp: str) -> None:
        query = "INSERT INTO warnings (user_id, guild_id, moderator_id, reason, timestamp) VALUES (?, ?, ?, ?, ?)"
        await self.execute(query, (user_id, guild_id, moderator_id, reason, timestamp))

    async def get_warnings(self, user_id: int, guild_id: int) -> List[Tuple]:
        query = "SELECT id, moderator_id, reason, timestamp FROM warnings WHERE user_id = ? AND guild_id = ?"
        return await self.fetchall(query, (user_id, guild_id))

    async def clear_warnings(self, user_id: int, guild_id: int) -> None:
        query = "DELETE FROM warnings WHERE user_id = ? AND guild_id = ?"
        await self.execute(query, (user_id, guild_id))

# Create a singleton instance to be imported by cogs
from config import DATABASE_URL
db = DatabaseManager(DATABASE_URL)
