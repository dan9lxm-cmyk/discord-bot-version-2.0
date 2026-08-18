"""
Кастомные исключения бота.
"""

class BotError(Exception):
    """Базовая ошибка бота"""
    pass

class DatabaseError(BotError):
    """Ошибка работы с базой данных (JSON)"""
    pass

class ConfigError(BotError):
    """Ошибка конфигурации"""
    pass

class PermissionError(BotError):
    """Ошибка прав доступа"""
    pass

class ChannelNotFoundError(BotError):
    """Канал не найден"""
    pass

class RoleNotFoundError(BotError):
    """Роль не найдена"""
    pass

class ApplicationError(BotError):
    """Ошибка при работе с анкетами"""
    pass

class ChatError(BotError):
    """Ошибка при работе с чатами"""
    pass
