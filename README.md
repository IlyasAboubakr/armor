# Premium Discord Bot

A highly aesthetic, professional Discord bot offering mass-renaming, robust direct messaging (DMs), moderation tools, and utility commands with custom, premium embeds. Built with `discord.py`.

## Features
- **Premium Embeds**: Every command response features a sleek, unified "cyber/minimalist" aesthetic with dynamic footers and headers.
- **Mass Rename Operations**: Effortlessly prefix every nickname in your server or reset them to default in one command.
- **Global Transmissions**: Broadcast professional embedded DMs to specific members or your entire server.
- **Moderation Core**: Includes Kick, Ban, Unban, Timeout, Untimeout, Purge, Lock, Unlock, and Slowmode.
- **Warning System**: Persistent SQLite-backed warning system to track user infractions.
- **Utility Suite**: Server statistics, user lookups, social media links, and latency pinging.

## Prerequisites
- Python 3.12+ (if running locally)
- Docker & Docker Compose (if containerizing)

## Installation & Local Development

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/premium-discord-bot.git
   cd premium-discord-bot
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure the environment:**
   Copy `.env.example` to `.env` and insert your Discord bot token:
   ```bash
   cp .env.example .env
   ```
   *Edit `.env` and set `DISCORD_TOKEN=your_token_here`*

4. **Run the bot:**
   ```bash
   python bot.py
   ```

## Docker & Docker Compose

Deploy the bot instantly using Docker Compose. The database and logs will be persistently stored on your host machine.

```bash
docker-compose up -d --build
```
To view logs:
```bash
docker-compose logs -f
```

## Deployment

### Railway Deployment
1. Connect your GitHub repository to [Railway](https://railway.app/).
2. Under "Variables", add `DISCORD_TOKEN`.
3. Railway will automatically detect the `Dockerfile` and build your bot.
4. *Note: If using Railway, SQLite will reset on every redeploy unless you attach a persistent volume or switch to PostgreSQL.*

### Ubuntu VPS Deployment
1. SSH into your VPS.
2. Clone the repository and configure `.env`.
3. Install Docker: `sudo apt install docker.io docker-compose`
4. Run `sudo docker-compose up -d --build`.

## Architecture
This bot uses a modular Cog-based architecture for infinite scalability.
- **`bot.py`**: The main launcher and initialization sequence.
- **`cogs/`**: Contains segmented logic (`admin`, `moderation`, `utility`, `errors`).
- **`database/`**: Abstracted database layer (currently configured for SQLite, easily adaptable to PostgreSQL).
- **`logs/`**: Automatically rotates daily log files.

## Contributing
Please see `CONTRIBUTING.md` for guidelines on how to contribute to this project.

## License
Distributed under the MIT License. See `LICENSE` for more information.
