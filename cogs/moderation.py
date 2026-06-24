import discord
from discord import app_commands
from discord.ext import commands
from datetime import timedelta, datetime, timezone
from utils.embeds import create_embed
from database.db import db

class Moderation(commands.Cog):
    """Moderation commands for keeping the server safe."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.hybrid_command(name="kick", description="Kick a member from the server.")
    @app_commands.default_permissions(administrator=True)
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def kick(self, ctx: commands.Context, member: discord.Member, *, reason: str = "No reason provided") -> None:
        await ctx.defer()
        try:
            await member.kick(reason=reason)
            await ctx.send(embed=create_embed("Member Kicked", f"**Target:** {member.mention}\n**Reason:** `{reason}`", color=0x00FFCC, bot_user=self.bot.user))
        except discord.Forbidden:
            await ctx.send(embed=create_embed("Action Failed", "I do not have permission to kick this member.", color=0xFF0055, bot_user=self.bot.user))

    @commands.hybrid_command(name="ban", description="Ban a member from the server.")
    @app_commands.default_permissions(administrator=True)
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def ban(self, ctx: commands.Context, member: discord.Member, *, reason: str = "No reason provided") -> None:
        await ctx.defer()
        try:
            await member.ban(reason=reason)
            await ctx.send(embed=create_embed("Member Banned", f"**Target:** {member.mention}\n**Reason:** `{reason}`", color=0x00FFCC, bot_user=self.bot.user))
        except discord.Forbidden:
            await ctx.send(embed=create_embed("Action Failed", "I do not have permission to ban this member.", color=0xFF0055, bot_user=self.bot.user))

    @commands.hybrid_command(name="unban", description="Unban a user by ID.")
    @app_commands.default_permissions(administrator=True)
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def unban(self, ctx: commands.Context, user_id: str, *, reason: str = "No reason provided") -> None:
        await ctx.defer()
        try:
            user = await self.bot.fetch_user(int(user_id))
            await ctx.guild.unban(user, reason=reason)
            await ctx.send(embed=create_embed("User Unbanned", f"**Target:** {user.mention}\n**Reason:** `{reason}`", color=0x00FFCC, bot_user=self.bot.user))
        except (ValueError, discord.NotFound):
            await ctx.send(embed=create_embed("Action Failed", "Invalid user ID or user not found.", color=0xFF0055, bot_user=self.bot.user))
        except discord.Forbidden:
            await ctx.send(embed=create_embed("Action Failed", "I do not have permission to unban members.", color=0xFF0055, bot_user=self.bot.user))

    @commands.hybrid_command(name="timeout", description="Timeout a member.")
    @app_commands.default_permissions(administrator=True)
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def timeout(self, ctx: commands.Context, member: discord.Member, minutes: int, *, reason: str = "No reason provided") -> None:
        await ctx.defer()
        duration = timedelta(minutes=minutes)
        try:
            await member.timeout(duration, reason=reason)
            await ctx.send(embed=create_embed("Member Timed Out", f"**Target:** {member.mention}\n**Duration:** `{minutes}m`\n**Reason:** `{reason}`", color=0x00FFCC, bot_user=self.bot.user))
        except discord.Forbidden:
            await ctx.send(embed=create_embed("Action Failed", "I do not have permission to timeout this member.", color=0xFF0055, bot_user=self.bot.user))

    @commands.hybrid_command(name="untimeout", description="Remove timeout from a member.")
    @app_commands.default_permissions(administrator=True)
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def untimeout(self, ctx: commands.Context, member: discord.Member, *, reason: str = "No reason provided") -> None:
        await ctx.defer()
        try:
            await member.timeout(None, reason=reason)
            await ctx.send(embed=create_embed("Timeout Removed", f"**Target:** {member.mention}\n**Reason:** `{reason}`", color=0x00FFCC, bot_user=self.bot.user))
        except discord.Forbidden:
            await ctx.send(embed=create_embed("Action Failed", "I do not have permission to remove timeouts.", color=0xFF0055, bot_user=self.bot.user))

    @commands.hybrid_command(name="purge", description="Delete messages in the current channel.")
    @app_commands.default_permissions(administrator=True)
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def purge(self, ctx: commands.Context, amount: int = None) -> None:
        await ctx.defer()
        if amount is not None and amount < 1:
            await ctx.send(embed=create_embed("Invalid Amount", "Please specify an amount greater than 0.", color=0xFF0055, bot_user=self.bot.user))
            return
            
        limit = amount + 1 if amount is not None else None
        deleted = await ctx.channel.purge(limit=limit)
        
        # When using prefix commands, the command message itself is deleted. 
        # For an accurate count, we roughly display len(deleted).
        await ctx.send(embed=create_embed("Messages Purged", f"Deleted `{len(deleted)}` messages successfully.", color=0x00FFCC, bot_user=self.bot.user), delete_after=5)

    @commands.hybrid_command(name="lock", description="Lock the current channel.")
    @app_commands.default_permissions(administrator=True)
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def lock(self, ctx: commands.Context) -> None:
        await ctx.defer()
        overwrite = ctx.channel.overwrites_for(ctx.guild.default_role)
        overwrite.send_messages = False
        await ctx.channel.set_permissions(ctx.guild.default_role, overwrite=overwrite)
        await ctx.send(embed=create_embed("Channel Locked", "This channel is now locked for everyone.", color=0xFF0055, bot_user=self.bot.user))

    @commands.hybrid_command(name="unlock", description="Unlock the current channel.")
    @app_commands.default_permissions(administrator=True)
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def unlock(self, ctx: commands.Context) -> None:
        await ctx.defer()
        overwrite = ctx.channel.overwrites_for(ctx.guild.default_role)
        overwrite.send_messages = None
        await ctx.channel.set_permissions(ctx.guild.default_role, overwrite=overwrite)
        await ctx.send(embed=create_embed("Channel Unlocked", "This channel is now unlocked for everyone.", color=0x00FFCC, bot_user=self.bot.user))

    @commands.hybrid_command(name="slowmode", description="Set slowmode for the current channel.")
    @app_commands.default_permissions(administrator=True)
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def slowmode(self, ctx: commands.Context, seconds: int) -> None:
        await ctx.defer()
        await ctx.channel.edit(slowmode_delay=seconds)
        await ctx.send(embed=create_embed("Slowmode Updated", f"Slowmode is now set to `{seconds}` seconds.", color=0x00FFCC, bot_user=self.bot.user))

    @commands.hybrid_command(name="warn", description="Warn a member.")
    @app_commands.default_permissions(administrator=True)
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def warn(self, ctx: commands.Context, member: discord.Member, *, reason: str) -> None:
        await ctx.defer()
        timestamp = datetime.now(tz=timezone.utc).isoformat()
        await db.add_warning(member.id, ctx.guild.id, ctx.author.id, reason, timestamp)
        await ctx.send(embed=create_embed("Member Warned", f"**Target:** {member.mention}\n**Reason:** `{reason}`", color=0xFFAA00, bot_user=self.bot.user))

    @commands.hybrid_command(name="warnings", description="View warnings for a member.")
    @app_commands.default_permissions(administrator=True)
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def warnings_cmd(self, ctx: commands.Context, member: discord.Member) -> None:
        await ctx.defer()
        rows = await db.get_warnings(member.id, ctx.guild.id)
        
        if not rows:
            await ctx.send(embed=create_embed("Warning Log", f"No warnings found for {member.mention}.", color=0x2b2d31, bot_user=self.bot.user))
            return
            
        embed = create_embed("Warning Log", f"Displaying records for {member.mention}.", color=0xFFAA00, bot_user=self.bot.user)
        for row in rows:
            warn_id, mod_id, reason, ts = row
            date_str = datetime.fromisoformat(ts).strftime("%Y-%m-%d %H:%M")
            embed.add_field(name=f"► Record #{warn_id}", value=f"**Moderator:** <@{mod_id}>\n**Date:** `{date_str}`\n**Reason:** `{reason}`", inline=False)
            
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="clearwarnings", description="Clear warnings for a member.")
    @app_commands.default_permissions(administrator=True)
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def clearwarnings(self, ctx: commands.Context, member: discord.Member) -> None:
        await ctx.defer()
        await db.clear_warnings(member.id, ctx.guild.id)
        await ctx.send(embed=create_embed("Warnings Cleared", f"All warning records for {member.mention} have been erased from the system.", color=0x00FFCC, bot_user=self.bot.user))

async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Moderation(bot))
