"""
Логирование ошибок в канал и файл.
"""

import sys
import traceback
import logging
import asyncio
from datetime import datetime

import discord

from core.constants import C
from core.bot import bot
from utils.embed_builder import nice_embed

ERROR_CHANNEL_NAME = "🐛・ошибки・бота・"


async def ensure_error_channel(guild: discord.Guild) -> discord.TextChannel:
    """Создаёт канал для ошибок, если его нет"""
    channel = discord.utils.get(guild.channels, name=ERROR_CHANNEL_NAME)
    if channel:
        return channel
    
    overwrites = {
        guild.default_role: discord.PermissionOverwrite(view_channel=False),
        guild.me: discord.PermissionOverwrite(
            view_channel=True,
            send_messages=True,
            read_message_history=True
        )
    }
    for role in guild.roles:
        if role.permissions.administrator:
            overwrites[role] = discord.PermissionOverwrite(
                view_channel=True,
                send_messages=False,
                read_message_history=True
            )
    
    return await guild.create_text_channel(
        ERROR_CHANNEL_NAME,
        overwrites=overwrites,
        topic="Сюда бот присылает свои ошибки. Доступ только у администрации."
    )


async def send_error_log(title: str, text: str, guild: discord.Guild = None):
    """Отправляет ошибку в канал ошибок"""
    try:
        targets = [guild] if guild else list(bot.guilds)
        for g in targets:
            if not g:
                continue
            channel = discord.utils.get(g.channels, name=ERROR_CHANNEL_NAME)
            if not channel:
                channel = await ensure_error_channel(g)
            if not channel:
                continue
            
            text = str(text)
            chunks = [text[i:i+1000] for i in range(0, len(text), 1000)] or ["-"]
            
            embed = nice_embed(
                f"🐛 {title}",
                f"**Время:** <t:{int(datetime.now().timestamp())}:F>",
                color=C.RED,
                footer="🛠 Журнал ошибок бота"
            )
            embed.add_field(name="📄 Детали", value=f"```\n{chunks[0]}\n```", inline=False)
            await channel.send(embed=embed)
            for extra in chunks[1:]:
                await channel.send(f"```\n{extra}\n```")
    except Exception as e:
        print(f"❌ Ошибка отправки в канал ошибок: {e}")


def log_error_sync(title: str, text: str):
    """Для синхронного кода"""
    try:
        loop = getattr(bot, 'loop', None)
        if loop and loop.is_running():
            asyncio.run_coroutine_threadsafe(send_error_log(title, text), loop)
    except Exception:
        pass


def log_exc(title: str, e: Exception):
    """Печатает ошибку в консоль И дублирует в канал ошибок"""
    print(f"❌ {title}: {e}")
    try:
        log_error_sync(title, f"{e}\n{traceback.format_exc()}")
    except Exception:
        pass


def setup_exception_handler():
    """Глобальный обработчик необработанных исключений"""
    def global_exception_handler(exc_type, exc_value, exc_traceback):
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return
        error_msg = (
            f"Необработанное исключение: {exc_type.__name__}: {exc_value}\n"
            f"{''.join(traceback.format_tb(exc_traceback))}"
        )
        logging.critical(error_msg)
        print(f"💀 КРИТИЧЕСКАЯ ОШИБКА: {error_msg}")
        log_error_sync("Критическая ошибка", error_msg)
    
    sys.excepthook = global_exception_handler
