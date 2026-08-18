"""
Валидация ввода пользователей.
"""

import re
from typing import Optional


def validate_discord_id(text: str) -> Optional[int]:
    """Проверяет, является ли строка валидным Discord ID"""
    try:
        value = int(text)
        if 100000000000000000 < value < 999999999999999999:
            return value
        return None
    except ValueError:
        return None


def validate_hex_color(text: str) -> Optional[str]:
    """Проверяет HEX цвет (#RRGGBB или RRGGBB)"""
    match = re.fullmatch(r'#?([0-9a-fA-F]{6})', str(text).strip())
    if match:
        return f"#{match.group(1)}"
    return None


def validate_time_hours(text: str) -> Optional[float]:
    """Проверяет, является ли строка валидным количеством часов"""
    try:
        value = float(text)
        if value > 0 and value <= 720:  # максимум 30 дней
            return value
        return None
    except ValueError:
        return None


def validate_integer(text: str, min_val: int = 1, max_val: int = 100) -> Optional[int]:
    """Проверяет целое число в диапазоне"""
    try:
        value = int(text)
        if min_val <= value <= max_val:
            return value
        return None
    except ValueError:
        return None
