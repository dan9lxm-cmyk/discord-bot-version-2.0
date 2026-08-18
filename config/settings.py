"""
Глобальные настройки бота.
Загружаются из .env
"""

import os
from dotenv import load_dotenv

load_dotenv()

# === Основные настройки ===
COMMAND_PREFIX = os.environ.get("COMMAND_PREFIX", "$")
ENV = os.environ.get("ENV", "development")
DISCORD_TOKEN = os.environ.get("DISCORD_TOKEN")

# === AI ===
AI_API_KEY = os.environ.get("AI_API_KEY", "")
AI_BASE_URL = os.environ.get("AI_BASE_URL", "https://api.openai.com/v1")
AI_MODEL = os.environ.get("AI_MODEL", "gpt-4o-mini")

# === Логи ===
LOG_CHANNEL_ID = int(os.environ.get("LOG_CHANNEL_ID", 0)) if os.environ.get("LOG_CHANNEL_ID") else None

# === Константы ===
MAX_CHATS_PER_APPLICATION = 3
GAMES_MAX = 25  # Лимит Discord-селекта

# === Проверка ===
if not DISCORD_TOKEN:
    raise ValueError("❌ DISCORD_TOKEN не найден в .env!")
