"""
Сервис для работы с чатами.
"""

import re
import random
from datetime import datetime
from typing import Optional, Tuple

import discord

from services.base import BaseService
from core.database import db
from utils.logging import log_exc
from utils.safe import safe_get_channel
from utils.formatters import clean_name


class ChatService(BaseService):
    """Управление чатами между пользователями"""
    
    def __init__(self):
        super().__init__()
        self.max_chats = self.config.get_setting("max_chats_per_application", 3)
    
    # =====================================================================
    # РАБОТА С JSON
    # =====================================================================
    
    def get_active_chats(self):
        return self.db.get_active_chats().get("chats", {})
    
    def save_active_chats(self, data):
        self.db.save_active_chats({"chats": data})
    
    def get_chat_history(self):
        return self.db.get_chat_history().get("chats", {})
    
    def save_chat_history(self, data):
        self.db.save_chat_history({"chats": data})
    
    def get_temp_channels(self):
        return self.db.get_temp_channels().get("channels", {})
    
    def save_temp_channels(self, data):
        self.db.save_temp_channels({"channels": data})
    
    # =====================================================================
    # УПРАВЛЕНИЕ ЧАТАМИ
    # =====================================================================
    
    def start_chat(self, application_id: str, from_user_id: str, to_user_id: str, is_anonymous: bool = False) -> str:
        """Создать новый чат"""
        data = self.get_active_chats()
        chat_id = f"chat_{application_id}_{from_user_id}_{int(datetime.now().timestamp())}"
        
        # Проверяем, нет ли уже активного чата между ними
        for existing_id, chat in data.items():
            if chat.get("is_active", False):
                users = {chat.get("from_user_id"), chat.get("to_user_id")}
                if {from_user_id, to_user_id} == users:
                    return existing_id
        
        data[chat_id] = {
            "application_id": str(application_id),
            "from_user_id": str(from_user_id),
            "to_user_id": str(to_user_id),
            "started_at": datetime.now().isoformat(),
            "is_active": True,
            "messages": [],
            "channel_id": None,
            "is_anonymous": is_anonymous
        }
        self.save_active_chats(data)
        return chat_id
    
    def end_chat(self, chat_id: str) -> bool:
        """Завершить чат"""
        data = self.get_active_chats()
        if chat_id in data and data[chat_id].get("is_active", False):
            data[chat_id]["is_active"] = False
            data[chat_id]["ended_at"] = datetime.now().isoformat()
            self.save_active_chats(data)
            return True
        return False
    
    def get_chat_by_id(self, chat_id: str) -> Optional[dict]:
        """Получить чат по ID"""
        data = self.get_active_chats()
        return data.get(chat_id)
    
    def get_chat_by_channel(self, channel_id: int) -> Tuple[Optional[str], Optional[dict]]:
        """Найти чат по ID канала"""
        data = self.get_active_chats()
        for chat_id, chat in data.items():
            if chat.get("is_active", False) and str(chat.get("channel_id")) == str(channel_id):
                return chat_id, chat
        return None, None
    
    def get_active_chats_for_user(self, user_id: str) -> list:
        """Получить все активные чаты пользователя"""
        data = self.get_active_chats()
        result = []
        for chat_id, chat in data.items():
            if chat.get("is_active", False):
                if str(chat.get("from_user_id")) == str(user_id) or str(chat.get("to_user_id")) == str(user_id):
                    result.append((chat_id, chat))
        return result
    
    def get_active_chat_between_users(self, user_a: str, user_b: str) -> Tuple[Optional[str], Optional[dict]]:
        """Найти активный чат между двумя пользователями"""
        data = self.get_active_chats()
        for chat_id, chat in data.items():
            if not chat.get("is_active", False):
                continue
            users = {chat.get("from_user_id"), chat.get("to_user_id")}
            if {user_a, user_b} == users:
                return chat_id, chat
        return None, None
    
    def add_message(self, chat_id: str, from_user_id: str, message: str) -> bool:
        """Добавить сообщение в чат"""
        data = self.get_active_chats()
        if chat_id in data and data[chat_id].get("is_active", False):
            data[chat_id]["messages"].append({
                "from": str(from_user_id),
                "message": message,
                "timestamp": datetime.now().isoformat()
            })
            self.save_active_chats(data)
            return True
        return False
    
    def get_messages(self, chat_id: str, limit: int = 50) -> list:
        """Получить последние сообщения чата"""
        chat = self.get_chat_by_id(chat_id)
        if chat:
            return chat.get("messages", [])[-limit:]
        return []
    
    def get_other_user(self, chat_id: str, user_id: str) -> Optional[str]:
        """Получить ID собеседника"""
        chat = self.get_chat_by_id(chat_id)
        if chat:
            if str(chat.get("from_user_id")) == str(user_id):
                return chat.get("to_user_id")
            elif str(chat.get("to_user_id")) == str(user_id):
                return chat.get("from_user_id")
        return None
    
    # =====================================================================
    # АРХИВАЦИЯ
    # =====================================================================
    
    def archive_chat(self, chat_id: str, channel: discord.TextChannel) -> bool:
        """Архивировать чат в канал архива"""
        try:
            chat_data = self.get_chat_by_id(chat_id)
            if not chat_data:
                return False
            
            messages = chat_data.get("messages", [])
            if not messages:
                return False
            
            # Формируем историю
            history_lines = []
            for msg in messages:
                timestamp = datetime.fromisoformat(msg["timestamp"]).strftime("%d.%m.%Y %H:%M:%S")
                history_lines.append(f"[{timestamp}] {msg['from']}: {msg['message']}")
            
            full_history = "\n".join(history_lines)
            
            # Сохраняем в историю
            history = self.db.get_chat_history()
            history["chats"][chat_id] = {
                "user1_id": chat_data.get("from_user_id"),
                "user2_id": chat_data.get("to_user_id"),
                "is_anonymous": chat_data.get("is_anonymous", False),
                "started_at": chat_data.get("started_at"),
                "ended_at": chat_data.get("ended_at", datetime.now().isoformat()),
                "messages": messages,
                "full_history": full_history
            }
            self.db.save_chat_history(history)
            return True
        except Exception as e:
            log_exc("Ошибка архивации чата", e)
            return False
