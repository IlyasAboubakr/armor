import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Essential Bot Settings
TOKEN = os.getenv("DISCORD_TOKEN")
COMMAND_PREFIX = os.getenv("COMMAND_PREFIX", "!")

# Database Settings
# Supports transitioning from SQLite to Postgres in the future
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///bot_database.db")

# Logging Settings
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
