"""
Форматирование текста, дат и чисел.
"""

import re
from datetime import datetime
from typing import Optional


def trunc(text: str, length: int = 100) -> str:
    """Обрезает текст до указанной длины с многоточием"""
    if not text:
        return ""
    text = str(text)
    if len(text) <= length:
        return text
    return text[:length] + "..."


def parse_time_spec(text: str, default_hours: float = 24, default_reminder: float = 6) -> tuple:
    """
    Парсит строку вида "24/6" или "12"
    Возвращает (hours, reminder_hours)
    """
    try:
        parts = text.split("/")
        if len(parts) >= 2:
            return float(parts[0]), float(parts[1])
        return float(parts[0]), default_reminder
    except Exception:
        return default_hours, default_reminder


def parse_hex_color(text: str) -> Optional[str]:
    """Парсит HEX цвет из строки. Возвращает #RRGGBB или None"""
    if not text:
        return None
    match = re.fullmatch(r'#?([0-9a-fA-F]{6})', str(text).strip())
    if not match:
        return None
    return f"#{match.group(1)}"


def is_valid_emoji(text: str) -> bool:
    """Проверяет, является ли строка валидным эмодзи"""
    import discord
    text = (text or "").strip()
    if not text or len(text) > 16:
        return False
    try:
        pe = discord.PartialEmoji.from_str(text)
    except Exception:
        return False
    if pe.id is not None:
        return False  # кастомный эмодзи — не допускаем
    name = pe.name or ""
    if not name or name.isalnum():
        return False
    if any(c.isspace() for c in name):
        return False
    return True


def days_between(dt1: datetime, dt2: datetime) -> float:
    """Разница в днях между двумя датами"""
    delta = dt2 - dt1
    return delta.total_seconds() / 86400


def timestamp_alt(dt: datetime) -> Optional[int]:
    """Unix-timestamp для Discord (<t:timestamp:R>)"""
    if not dt:
        return None
    return int(dt.timestamp())


def is_default_avatar(member) -> bool:
    """Проверяет, стандартный ли аватар у участника"""
    try:
        return "cdn.discordapp.com/embed/avatars/" in str(member.display_avatar.url)
    except Exception:
        return False


def clean_name(name: str, max_len: int = 24) -> str:
    """Очищает имя от спецсимволов для использования в названиях каналов"""
    clean = re.sub(r'[^a-zA-Z0-9а-яА-ЯёЁ ]', '', str(name))[:max_len]
    return clean or "ГС"
