"""
Discord Premium Utility & Moderation Bot
=========================================
A highly aesthetic Discord bot offering mass-renaming, DMs,
moderation, and utility commands with custom embeds.

This is the main entry point (launcher) for the bot.
"""

import asyncio
import logging
import os
import sys
import time
from logging.handlers import TimedRotatingFileHandler
from datetime import datetime

import discord
from discord.ext import commands

# Import configurations
try:
    from config import TOKEN, COMMAND_PREFIX, LOG_LEVEL
except ImportError:
    print("CRITICAL: Failed to load configuration. Please ensure config.py and .env are set up correctly.")
    sys.exit(1)

# ---------------------------------------------------------------------------
# Logging Setup
# ---------------------------------------------------------------------------
os.makedirs("logs", exist_ok=True)
logger = logging.getLogger("premium_bot")
logger.setLevel(getattr(logging, LOG_LEVEL.upper(), logging.INFO))

formatter = logging.Formatter("%(asctime)s │ %(levelname)-8s │ %(name)-15s │ %(message)s", datefmt="%Y-%m-%d %H:%M:%S")

# Console Handler
ch = logging.StreamHandler(sys.stdout)
ch.setFormatter(formatter)
logger.addHandler(ch)

# Daily Rotating File Handler
fh = TimedRotatingFileHandler("logs/bot.log", when="midnight", interval=1, backupCount=7, encoding="utf-8")
fh.setFormatter(formatter)
logger.addHandler(fh)

# Optional: Silence overly verbose discord logs unless debugging
discord_logger = logging.getLogger("discord")
discord_logger.setLevel(logging.WARNING)

# ---------------------------------------------------------------------------
# Bot Setup
# ---------------------------------------------------------------------------
intents = discord.Intents.default()
intents.members = True
intents.message_content = True

class PremiumBot(commands.Bot):
    def __init__(self):
        super().__init__(
            command_prefix=commands.when_mentioned_or(COMMAND_PREFIX),
            intents=intents,
            help_command=None
        )
        self.startup_time = time.time()

    async def setup_hook(self) -> None:
        """Load all cogs and sync commands globally or per-guild."""
        logger.info("Initializing bot setup sequence...")
        
        # Load Cogs dynamically
        for filename in os.listdir("./cogs"):
            if filename.endswith(".py") and not filename.startswith("__"):
                cog_name = filename[:-3]
                try:
                    await self.load_extension(f"cogs.{cog_name}")
                    logger.info("Loaded cog: %s", cog_name)
                except Exception as e:
                    logger.exception("Failed to load cog %s", cog_name)

    async def on_ready(self) -> None:
        """Executed when the bot is fully connected to the Discord gateway."""
        logger.info("Gateway connection established.")
        
        # Sync slash commands
        try:
            for guild in self.guilds:
                self.tree.copy_global_to(guild=guild)
                await self.tree.sync(guild=guild)
            logger.info("Synced commands to %d guild(s)", len(self.guilds))
        except Exception as exc:
            logger.error("Failed to sync commands: %s", exc)

        # Startup Summary
        elapsed = round(time.time() - self.startup_time, 2)
        print("="*50)
        print(f"BOT ONLINE: {self.user} (ID: {self.user.id})")
        print(f"DISCORD.PY: {discord.__version__}")
        print(f"PYTHON:     {sys.version.split(' ')[0]}")
        print(f"GUILDS:     {len(self.guilds)}")
        print(f"LATENCY:    {round(self.latency * 1000)}ms")
        print(f"STARTUP:    {elapsed}s")
        print("="*50)

# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------
def main() -> None:
    if not TOKEN or TOKEN == "your_token_here":
        logger.critical("Valid DISCORD_TOKEN not found. Check your .env file.")
        sys.exit(1)
        
    logger.info("Starting up system...")
    bot = PremiumBot()
    bot.run(TOKEN, log_handler=None)  # Disable default logging to use our custom setup

if __name__ == "__main__":
    main()
