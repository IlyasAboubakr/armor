import discord
from discord import app_commands
from discord.ext import commands
import logging
from utils.embeds import create_embed

logger = logging.getLogger("premium_bot.errors")

class Errors(commands.Cog):
    """Global error handlers."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        # Register the app_command error handler
        bot.tree.on_error = self.on_app_command_error

    async def on_app_command_error(self, interaction: discord.Interaction, error: app_commands.AppCommandError) -> None:
        logger.error("Command '%s' raised an error: %s", interaction.command.name if interaction.command else "unknown", error)
        
        embed = create_embed("System Error", "An unexpected error occurred during execution.", color=0xFF0055, bot_user=self.bot.user)
        try:
            if interaction.response.is_done():
                await interaction.followup.send(embed=embed, ephemeral=True)
            else:
                await interaction.response.send_message(embed=embed, ephemeral=True)
        except Exception:
            pass

    @commands.Cog.listener()
    async def on_command_error(self, ctx: commands.Context, error: commands.CommandError) -> None:
        logger.error("Command '%s' raised an error: %s", ctx.command.name if ctx.command else "unknown", error)
        
        if isinstance(error, commands.CommandNotFound):
            return

        msg = "An unexpected error occurred."
        if isinstance(error, commands.MissingPermissions):
            msg = "Access Denied. You do not have the required permissions."
        elif isinstance(error, commands.MissingRequiredArgument):
            msg = f"**Missing Argument:** `{error.param.name}`\n**Usage:** `{ctx.prefix}{ctx.command.name} {ctx.command.signature}`"
        elif isinstance(error, commands.CheckFailure):
            msg = "Access Denied. A security check failed."

        embed = create_embed("Execution Failed", msg, color=0xFF0055, bot_user=self.bot.user)
        try:
            await ctx.send(embed=embed)
        except Exception:
            pass

async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Errors(bot))
