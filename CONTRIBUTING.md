# Contributing

First off, thank you for considering contributing to this bot! It's people like you that make open source such a great community.

## How to contribute

1. Fork the repository.
2. Create a new branch (`git checkout -b feature/amazing-feature`).
3. Make your changes.
4. Run `python bot.py` locally to ensure no syntax errors and your commands work.
5. Commit your changes (`git commit -m 'Add some amazing feature'`).
6. Push to the branch (`git push origin feature/amazing-feature`).
7. Open a Pull Request.

## Code Style

- Use Python Type Hinting (`-> None`, `: int`, etc.) for all commands and functions.
- Follow PEP-8 standards (using an auto-formatter like `black` is recommended).
- Ensure all commands use `create_embed` from `utils.embeds` for responses to maintain aesthetic consistency.
- Add descriptive docstrings to classes and commands.
