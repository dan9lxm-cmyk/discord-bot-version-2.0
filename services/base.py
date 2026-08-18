"""
Базовый класс для всех сервисов.
"""

from core.bot import bot
from core.database import db
from config.manager import config


class BaseService:
    """Базовый сервис с доступом к общим компонентам"""
    
    def __init__(self):
        self.bot = bot
        self.db = db
        self.config = config