import discord
from datetime import datetime, timezone

def create_embed(title: str, description: str = "", color: int = 0x2b2d31, bot_user: discord.ClientUser = None) -> discord.Embed:
    """
    Create a uniquely styled premium minimalist embed.
    
    Args:
        title (str): The title of the embed.
        description (str): The description of the embed.
        color (int): Hex color code for the embed.
        bot_user (discord.ClientUser): The bot user object to display its avatar.
        
    Returns:
        discord.Embed: The styled embed object.
    """
    embed = discord.Embed(
        title=f"◈ {title}",
        description=description,
        color=discord.Color(color),
        timestamp=datetime.now(tz=timezone.utc),
    )
    if bot_user:
        embed.set_author(name="SYSTEM CORE", icon_url=bot_user.display_avatar.url)
        embed.set_footer(text="CUBS E-Sports | Secure Network", icon_url=bot_user.display_avatar.url)
    return embed
