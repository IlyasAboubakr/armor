import discord
from discord import app_commands
from discord.ext import commands
import asyncio
from utils.embeds import create_embed

class Admin(commands.Cog):
    """Administrative commands for mass operations and direct messaging."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.hybrid_command(
        name="massrename",
        description="Prefix everyone's nickname, or leave prefix blank to reset nicknames (admin only).",
    )
    @app_commands.describe(prefix="The prefix to add (leave blank to reset all nicknames)")
    @app_commands.default_permissions(administrator=True)
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def massrename(self, ctx: commands.Context, *, prefix: str = None) -> None:
        """
        If prefix is provided, iterate through members and prefix their name.
        If prefix is None, strip any weird prefix and reset to base username.
        """
        guild: discord.Guild = ctx.guild  # type: ignore
        await ctx.defer()
        
        total, updated, skipped, failed = 0, 0, 0, 0
        is_reset = not prefix

        for member in guild.members:
            total += 1
            if member.bot:
                skipped += 1
                continue

            if is_reset:
                if not member.nick:
                    skipped += 1
                    continue
                new_nick = None
            else:
                profile_name = member.global_name or member.name
                new_nick = f"{prefix}{profile_name}"
                if len(new_nick) > 32:
                    new_nick = new_nick[:32]
                if member.nick == new_nick:
                    skipped += 1
                    continue

            try:
                await member.edit(nick=new_nick, reason="Mass rename command invoked")
                updated += 1
            except discord.Forbidden:
                failed += 1
            except Exception:
                failed += 1
                
            await asyncio.sleep(1)

        desc = f"Finished processing `{total}` members in **{guild.name}**."
        embed = create_embed("Mass Rename Operations", desc, color=0x00FFCC, bot_user=self.bot.user)
        embed.add_field(name="Mode", value="`RESET`" if is_reset else f"`PREFIX: {prefix}`", inline=False)
        embed.add_field(name="Updated", value=f"`{updated}`", inline=True)
        embed.add_field(name="Skipped", value=f"`{skipped}`", inline=True)
        embed.add_field(name="Failed", value=f"`{failed}`", inline=True)
        
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="dm", description="Send a direct message to a specific member.")
    @app_commands.default_permissions(administrator=True)
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def dm(self, ctx: commands.Context, member: discord.Member, *, message: str) -> None:
        await ctx.defer()
        embed = create_embed("Secure Transmission", message, color=0x00FFCC, bot_user=self.bot.user)
        if ctx.guild.icon:
            embed.set_author(name=f"Message from {ctx.guild.name}", icon_url=ctx.guild.icon.url)
        
        try:
            await member.send(embed=embed)
            await ctx.send(embed=create_embed("Transmission Successful", f"Message securely delivered to {member.mention}.", color=0x00FFCC, bot_user=self.bot.user))
        except discord.Forbidden:
            await ctx.send(embed=create_embed("Transmission Failed", f"Could not deliver message to {member.mention}. Their DMs may be closed.", color=0xFF0055, bot_user=self.bot.user))

    @commands.hybrid_command(name="dmall", description="Send a direct message to all server members.")
    @app_commands.default_permissions(administrator=True)
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def dmall(self, ctx: commands.Context, *, message: str) -> None:
        await ctx.defer()
        
        start_embed = create_embed("Global Transmission Initiated", "Beginning to broadcast message to all network members.\n`Status: Processing...`", color=0x00FFCC, bot_user=self.bot.user)
        msg_obj = await ctx.send(embed=start_embed)
        
        embed = create_embed("Server Broadcast", message, color=0x00FFCC, bot_user=self.bot.user)
        if ctx.guild.icon:
            embed.set_author(name=f"Announcement from {ctx.guild.name}", icon_url=ctx.guild.icon.url)
        
        success, failed = 0, 0
        
        for member in ctx.guild.members:
            if member.bot:
                continue
                
            try:
                await member.send(embed=embed)
                success += 1
            except discord.Forbidden:
                failed += 1
                
            await asyncio.sleep(2)  # Respect API rate limits
            
        end_embed = create_embed("Global Transmission Complete", f"**Successfully Broadcasted:** `{success}`\n**Failed (DMs Closed):** `{failed}`", color=0x00FFCC, bot_user=self.bot.user)
        await msg_obj.edit(embed=end_embed)

async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Admin(bot))
