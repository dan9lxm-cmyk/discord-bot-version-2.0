"""
Базовый класс для всех когов.
"""

from discord.ext import commands

from core.bot import bot
from core.database import db
from config.manager import config
from utils.logging import log_exc
from utils.permissions import admin_only, moderator_only


class BaseCog(commands.Cog):
    """Базовый ког с общими методами"""
    
    def __init__(self):
        self.bot = bot
        self.db = db
        self.config = config
    
    def log_error(self, title: str, error: Exception):
        """Логирование ошибки"""
        log_exc(title, error)
