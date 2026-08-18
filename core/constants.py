"""
Глобальные константы бота.
Не зависят от конфигурации сервера.
"""

import discord
from datetime import datetime

# =====================================================================
# ДИЗАЙН-СИСТЕМА
# =====================================================================

class C:
    """Цвета для эмбедов"""
    PINK = discord.Color.from_rgb(255, 182, 193)
    BLUE = discord.Color.from_rgb(100, 149, 237)
    GREEN = discord.Color.from_rgb(87, 199, 133)
    RED = discord.Color.from_rgb(230, 90, 90)
    GOLD = discord.Color.from_rgb(240, 190, 80)
    PURPLE = discord.Color.from_rgb(167, 139, 250)
    ORANGE = discord.Color.from_rgb(255, 165, 0)
    GRAY = discord.Color.from_rgb(120, 120, 130)

DIV = "┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈"
FOOTER_TEXT = "🌸 Тяньмэнь • Небесные Врата"
NO_PING = discord.AllowedMentions(users=False, roles=False, everyone=False)

# =====================================================================
# ЦВЕТА РОЛЕЙ (дефолтные, переопределяются в конфиге)
# =====================================================================

GENDER_COLORS = {
    'male': discord.Color.blue(),
    'female': discord.Color.magenta()
}

AGE_COLORS = {
    'Меньше 16 лет': discord.Color.from_rgb(255, 182, 193),
    '16-17 лет': discord.Color.from_rgb(144, 238, 144),
    '18-24 лет': discord.Color.from_rgb(60, 179, 113),
    '25-29 лет': discord.Color.from_rgb(255, 165, 0),
    '30+ лет': discord.Color.from_rgb(218, 165, 32)
}

GAME_COLORS = [
    discord.Color.from_rgb(255, 99, 71),
    discord.Color.from_rgb(65, 105, 225),
    discord.Color.from_rgb(50, 205, 50),
    discord.Color.from_rgb(255, 215, 0),
    discord.Color.from_rgb(138, 43, 226),
    discord.Color.from_rgb(255, 105, 180),
    discord.Color.from_rgb(0, 206, 209),
    discord.Color.from_rgb(220, 20, 60),
    discord.Color.from_rgb(123, 104, 238),
    discord.Color.from_rgb(255, 140, 0),
    discord.Color.from_rgb(154, 205, 50),
    discord.Color.from_rgb(186, 85, 211)
]

# =====================================================================
# ВРЕМЕННЫЕ КОНСТАНТЫ (для обратной совместимости)
# =====================================================================

# Используются в старом коде, пока не перенесём всё в ConfigManager
# Постепенно будут удаляться
WELCOME_CHANNEL_NAME = "📌｜правила"
ROLE_CHANGE_CHANNEL_NAME = "🎭｜выбор-ролей"
DATING_CHANNEL_NAME = "💬｜общий-чат"  # временно, потом заменится на канал знакомств
GENERAL_CHAT_NAME = "💬｜общий-чат"
ARCHIVE_CHANNEL_NAME = "📦｜архив"
ERROR_CHANNEL_NAME = "🐛｜ошибки-бота"
ALT_CHECK_CHANNEL_NAME = "🔍｜проверка-альтов"
VOICE_CATEGORY_NAME = "🎤 ГОЛОСОВЫЕ КАНАЛЫ"
VOICE_HUB_NAME = "➕ Создать комнату"
NEWBIE_ROLE_NAME = "Новичок"
MAIN_ROLE_NAME = "🌸・Странник"
MAIN_ROLE_VARIATIONS = ["🌸・Странник", "Странник", "странник", "🌸・странник"]
MENTOR_ROLE_ID = None  # Будет браться из конфига
ALT_QUARANTINE_ROLE_NAME = "🕵️・Проверка"
