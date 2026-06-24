import discord
from discord import app_commands
from discord.ext import commands
import os
from utils.embeds import create_embed

class Utility(commands.Cog):
    """Utility commands for server and user information."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.hybrid_command(name="serverstats", description="Show detailed statistics about this server.")
    @commands.guild_only()
    async def serverstats(self, ctx: commands.Context) -> None:
        guild: discord.Guild = ctx.guild  # type: ignore
        await ctx.defer()

        total = guild.member_count or len(guild.members)
        humans = sum(1 for m in guild.members if not m.bot)
        bots = sum(1 for m in guild.members if m.bot)
        online = sum(1 for m in guild.members if m.status != discord.Status.offline)
        
        embed = create_embed("Server Analytics", f"Overview of **{guild.name}**", color=0x00FFCC, bot_user=self.bot.user)
        if guild.icon:
            embed.set_thumbnail(url=guild.icon.url)

        embed.add_field(name="► Members", value=f"`{total}` Total\n`{humans}` Humans\n`{bots}` Bots", inline=True)
        embed.add_field(name="► Channels", value=f"`{len(guild.text_channels)}` Text\n`{len(guild.voice_channels)}` Voice\n`{len(guild.categories)}` Categories", inline=True)
        embed.add_field(name="► Network", value=f"`{online}` Online\n`{len(guild.roles)-1}` Roles\n`{len(guild.emojis)}` Emojis", inline=True)
        embed.add_field(name="► Server Boosts", value=f"`{guild.premium_subscription_count or 0}` (Tier {guild.premium_tier})", inline=True)
        embed.add_field(name="► Creation Date", value=discord.utils.format_dt(guild.created_at, style="R"), inline=True)
        embed.add_field(name="► Owner", value=f"{guild.owner.mention}" if guild.owner else "`Unknown`", inline=True)

        await ctx.send(embed=embed)

    @commands.hybrid_command(name="user", description="Show detailed info about a member.")
    @app_commands.describe(member="The member to look up (defaults to yourself)")
    @commands.guild_only()
    async def user(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        target = member or ctx.author
        guild: discord.Guild = ctx.guild  # type: ignore
        await ctx.defer()

        roles = [r.mention for r in reversed(target.roles) if r != guild.default_role]
        role_str = ", ".join(roles[:10]) if roles else "`None`"
        if len(roles) > 10:
            role_str += f" … and `{len(roles) - 10}` more"

        joined = discord.utils.format_dt(target.joined_at, style="R") if target.joined_at else "`Unknown`"
        created = discord.utils.format_dt(target.created_at, style="R")

        embed = create_embed("User Profile", f"Data retrieved for {target.mention}", color=0x00FFCC, bot_user=self.bot.user)
        embed.set_thumbnail(url=target.display_avatar.url)
        
        embed.add_field(name="► Identifiers", value=f"**User:** `{target.name}`\n**Display:** `{target.global_name or 'N/A'}`\n**Nick:** `{target.nick or 'N/A'}`", inline=True)
        embed.add_field(name="► Temporal Data", value=f"**Joined:** {joined}\n**Created:** {created}", inline=True)
        embed.add_field(name=f"► Roles [{len(roles)}]", value=role_str, inline=False)

        await ctx.send(embed=embed)

    @commands.hybrid_command(name="socials", description="Get links to Cubs E-Sports social media.")
    @commands.guild_only()
    async def socials(self, ctx: commands.Context) -> None:
        await ctx.defer()
        embed = create_embed("Official Networks", "Stay connected with the Cubs E-Sports ecosystem.", color=0x00FFCC, bot_user=self.bot.user)
        
        embed.add_field(name="► Twitter / X", value="[x.com/Cubsesports1](https://x.com/Cubsesports1)\n`Live updates, announcements, news`", inline=False)
        embed.add_field(name="► Instagram", value="[@cubs.esports](https://www.instagram.com/cubs.esports/)\n`Team photos, behind-the-scenes`", inline=False)

        if os.path.exists("banner.gif"):
            file = discord.File("banner.gif", filename="banner.gif")
            embed.set_image(url="attachment://banner.gif")
            await ctx.send(file=file, embed=embed)
        else:
            await ctx.send(embed=embed)

    @commands.hybrid_command(name="ping", description="Check the bot's latency.")
    async def ping(self, ctx: commands.Context) -> None:
        await ctx.defer()
        latency = round(self.bot.latency * 1000)
        embed = create_embed("Network Status", f"**Websocket Latency:** `{latency}ms`", color=0x00FFCC, bot_user=self.bot.user)
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="avatar", description="Get a member's avatar.")
    async def avatar(self, ctx: commands.Context, member: discord.Member = None) -> None:
        await ctx.defer()
        target = member or ctx.author
        embed = create_embed("Avatar Retrieval", f"High-resolution image for {target.mention}", color=0x00FFCC, bot_user=self.bot.user)
        embed.set_image(url=target.display_avatar.url)
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="help", description="Show all available commands and what they do.")
    @commands.guild_only()
    async def help_cmd(self, ctx: commands.Context) -> None:
        await ctx.defer()

        embed = create_embed("Command Index", "Access granted. System capabilities listed below.", color=0x00FFCC, bot_user=self.bot.user)

        admin_cmds = (
            "**`/massrename [prefix]`**\n└ `Prefix all nicknames, or omit prefix to reset`\n"
            "**`/dm [member] [message]`**\n└ `Send a DM to a specific user`\n"
            "**`/dmall [message]`**\n└ `Broadcast a DM to all members (Rate-limited)`"
        )
        embed.add_field(name="► Admin Commands", value=admin_cmds, inline=False)

        mod_cmds = (
            "`/kick` • `/ban` • `/unban` • `/timeout` • `/untimeout`\n"
            "`/purge` • `/lock` • `/unlock` • `/slowmode`\n"
            "`/warn` • `/warnings` • `/clearwarnings`"
        )
        embed.add_field(name="► Moderation Commands", value=mod_cmds, inline=False)

        general_cmds = (
            "`/serverstats` • `/user` • `/socials` • `/ping` • `/avatar` • `/help`"
        )
        embed.add_field(name="► General Commands", value=general_cmds, inline=False)

        await ctx.send(embed=embed)

async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Utility(bot))
