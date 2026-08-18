"""
Простая команда для проверки работы бота.
"""

import discord
from discord.ext import commands

from core.constants import C
from utils.embed_builder import nice_embed


class PingCog(commands.Cog):
    """Проверка работы бота"""
    
    def __init__(self, bot):
        self.bot = bot
    
    @commands.hybrid_command(name='ping')
    async def ping(self, ctx: commands.Context):
        """Проверка работы бота"""
        latency = round(self.bot.latency * 1000)
        embed = nice_embed(
            "🏓 Pong!",
            f"Задержка: **{latency}мс**",
            color=C.GREEN
        )
        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(PingCog(bot))