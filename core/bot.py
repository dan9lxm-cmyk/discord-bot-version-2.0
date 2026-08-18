"""
Экземпляр бота.
Использует префикс из настроек.
"""

import discord
from discord.ext import commands

from config.settings import COMMAND_PREFIX, ENV

# =====================================================================
# INTENTS
# =====================================================================

intents = discord.Intents.default()
intents.members = True
intents.message_content = True
intents.guilds = True
intents.voice_states = True

# =====================================================================
# ЭКЗЕМПЛЯР БОТА
# =====================================================================

bot = commands.Bot(
    command_prefix=COMMAND_PREFIX,
    intents=intents,
    help_command=None,  # Отключаем стандартный help
    case_insensitive=True,
    allowed_mentions=discord.AllowedMentions(users=False, roles=False, everyone=False)
)

# =====================================================================
# ДЕКОРАТОРЫ ДЛЯ УДОБСТВА
# =====================================================================

def hybrid_command(*args, **kwargs):
    """Обёртка для hybrid_command с автоматическим удалением сообщения"""
    def decorator(func):
        wrapped = bot.hybrid_command(*args, **kwargs)(func)
        return wrapped
    return decorator

def command(*args, **kwargs):
    """Обёртка для command"""
    def decorator(func):
        wrapped = bot.command(*args, **kwargs)(func)
        return wrapped
    return decorator

# =====================================================================
# СТАТУС
# =====================================================================

async def set_status(activity: str = "🌸 Тяньмэнь", status: str = "online"):
    """Установить статус бота"""
    status_map = {
        "online": discord.Status.online,
        "idle": discord.Status.idle,
        "dnd": discord.Status.dnd,
        "invisible": discord.Status.invisible
    }
    await bot.change_presence(
        status=status_map.get(status, discord.Status.online),
        activity=discord.Activity(type=discord.ActivityType.playing, name=activity)
    )
