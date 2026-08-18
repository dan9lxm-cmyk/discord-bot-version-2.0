"""
Сервис для работы с анкетами знакомств.
"""

import re
from datetime import datetime

from services.base import BaseService
from core.database import db
from utils.logging import log_exc


class ApplicationService(BaseService):
    """Управление анкетами знакомств"""
    
    def __init__(self):
        super().__init__()
        self.max_chats = self.config.get_setting("max_chats_per_application", 3)
    
    def get_applications(self):
        """Получить все анкеты"""
        return self.db.get_applications().get("applications", {})
    
    def save_application(self, app_id: str, user_id: str, username: str, content: dict,
                         approved_by: str = None, guild_id: str = None) -> bool:
        """Сохранить анкету"""
        try:
            data = self.db.get_applications()
            data["applications"][app_id] = {
                "user_id": str(user_id),
                "username": username,
                "content": content,
                "approved_by": str(approved_by) if approved_by else None,
                "approved_at": datetime.now().isoformat(),
                "message_id": None,
                "guild_id": str(guild_id) if guild_id else None,
                "active_chats": 0,
                "max_chats": self.max_chats,
                "ratings": [],
                "rating_base": None,
                "is_active": True
            }
            self.db.save_applications(data)
            return True
        except Exception as e:
            log_exc("Ошибка сохранения анкеты", e)
            return False
    
    def delete_application(self, app_id: str) -> bool:
        """Удалить анкету"""
        try:
            data = self.db.get_applications()
            if app_id in data["applications"]:
                del data["applications"][app_id]
                self.db.save_applications(data)
                return True
            return False
        except Exception as e:
            log_exc("Ошибка удаления анкеты", e)
            return False
    
    def get_user_application(self, user_id: str):
        """Найти активную анкету пользователя"""
        data = self.db.get_applications()
        for app_id, app in data["applications"].items():
            if str(app.get("user_id")) == str(user_id) and app.get("is_active", True):
                return app_id, app
        return None, None
    
    def increment_active_chats(self, app_id: str) -> bool:
        """Увеличить счётчик активных чатов"""
        try:
            data = self.db.get_applications()
            if app_id in data["applications"]:
                data["applications"][app_id]["active_chats"] += 1
                self.db.save_applications(data)
                return True
            return False
        except Exception as e:
            log_exc("Ошибка увеличения счётчика чатов", e)
            return False
    
    def decrement_active_chats(self, app_id: str) -> bool:
        """Уменьшить счётчик активных чатов"""
        try:
            data = self.db.get_applications()
            if app_id in data["applications"]:
                current = data["applications"][app_id]["active_chats"]
                if current > 0:
                    data["applications"][app_id]["active_chats"] = current - 1
                    self.db.save_applications(data)
                return True
            return False
        except Exception as e:
            log_exc("Ошибка уменьшения счётчика чатов", e)
            return False
    
    def get_active_chats_count(self, app_id: str) -> int:
        """Получить количество активных чатов"""
        data = self.db.get_applications()
        return data["applications"].get(app_id, {}).get("active_chats", 0)
