"""
DataManager — единый менеджер для всех JSON-файлов.
Заменяет 15+ отдельных функций load_*/save_*.
"""

import json
import os
from typing import Any, Dict, Optional

DATA_DIR = os.environ.get("DATA_DIR", "data")


class DataManager:
    """Централизованное управление JSON-данными"""
    
    def __init__(self, data_dir: str = DATA_DIR):
        self.data_dir = data_dir
        self._cache: Dict[str, Dict] = {}
        
        # Дефолтные структуры для всех файлов
        self._defaults: Dict[str, Dict] = {
            "applications": {"applications": {}},
            "active_chats": {"chats": {}},
            "chat_history": {"chats": {}},
            "polls": {"simple": None, "pollvote": None},
            "giveaways": {"giveaways": {}},
            "alt_check": {"guilds": {}},
            "alt_defense": {"guilds": {}},
            "bot_settings": {},
            "games_list": {"games": None},
            "mentor_applications": {"apps": {}, "cooldowns": {}},
            "user_ratings": {"users": {}},
            "blocked_users": {"blocked": {}},
            "temp_channels": {"channels": {}},
            "temp_voice": {"channels": {}},
            "ai_chats": {"chats": {}},
        }
        
        # Создаём папку для данных
        os.makedirs(self.data_dir, exist_ok=True)
    
    def _get_path(self, name: str) -> str:
        """Полный путь к файлу"""
        return os.path.join(self.data_dir, f"{name}.json")
    
    def _load(self, name: str) -> Dict:
        """Загружает файл или создаёт дефолтный"""
        path = self._get_path(name)
        
        try:
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                return data
        except Exception as e:
            print(f"❌ Ошибка загрузки {name}.json: {e}")
        
        # Если файла нет — создаём дефолтный
        default = self._defaults.get(name, {})
        self._save(name, default)
        return default
    
    def _save(self, name: str, data: Dict):
        """Сохраняет данные в файл"""
        path = self._get_path(name)
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"❌ Ошибка сохранения {name}.json: {e}")
    
    # =====================================================================
    # ПУБЛИЧНЫЕ МЕТОДЫ
    # =====================================================================
    
    def get(self, name: str) -> Dict:
        """Получить данные из кэша или загрузить"""
        if name not in self._cache:
            self._cache[name] = self._load(name)
        return self._cache[name]
    
    def save(self, name: str, data: Dict):
        """Сохранить данные и обновить кэш"""
        self._cache[name] = data
        self._save(name, data)
    
    def update(self, name: str, key: str, value: Any):
        """Обновить конкретное поле и сохранить"""
        data = self.get(name)
        data[key] = value
        self.save(name, data)
    
    def delete(self, name: str):
        """Удалить файл и очистить кэш"""
        if name in self._cache:
            del self._cache[name]
        path = self._get_path(name)
        if os.path.exists(path):
            os.remove(path)
    
    def exists(self, name: str) -> bool:
        """Проверить существование файла"""
        return os.path.exists(self._get_path(name))
    
    # =====================================================================
    # УДОБНЫЕ МЕТОДЫ ДЛЯ КОНКРЕТНЫХ ФАЙЛОВ
    # =====================================================================
    
    def get_applications(self) -> Dict:
        return self.get("applications")
    
    def save_applications(self, data: Dict):
        self.save("applications", data)
    
    def get_active_chats(self) -> Dict:
        return self.get("active_chats")
    
    def save_active_chats(self, data: Dict):
        self.save("active_chats", data)
    
    def get_chat_history(self) -> Dict:
        return self.get("chat_history")
    
    def save_chat_history(self, data: Dict):
        self.save("chat_history", data)
    
    def get_polls(self) -> Dict:
        return self.get("polls")
    
    def save_polls(self, data: Dict):
        self.save("polls", data)
    
    def get_giveaways(self) -> Dict:
        return self.get("giveaways")
    
    def save_giveaways(self, data: Dict):
        self.save("giveaways", data)
    
    def get_alt_check(self) -> Dict:
        return self.get("alt_check")
    
    def save_alt_check(self, data: Dict):
        self.save("alt_check", data)
    
    def get_alt_defense(self) -> Dict:
        return self.get("alt_defense")
    
    def save_alt_defense(self, data: Dict):
        self.save("alt_defense", data)
    
    def get_bot_settings(self) -> Dict:
        return self.get("bot_settings")
    
    def save_bot_settings(self, data: Dict):
        self.save("bot_settings", data)
    
    def get_games_list(self) -> Dict:
        return self.get("games_list")
    
    def save_games_list(self, data: Dict):
        self.save("games_list", data)
    
    def get_mentor_apps(self) -> Dict:
        return self.get("mentor_applications")
    
    def save_mentor_apps(self, data: Dict):
        self.save("mentor_applications", data)
    
    def get_user_ratings(self) -> Dict:
        return self.get("user_ratings")
    
    def save_user_ratings(self, data: Dict):
        self.save("user_ratings", data)
    
    def get_blocked_users(self) -> Dict:
        return self.get("blocked_users")
    
    def save_blocked_users(self, data: Dict):
        self.save("blocked_users", data)
    
    def get_temp_channels(self) -> Dict:
        return self.get("temp_channels")
    
    def save_temp_channels(self, data: Dict):
        self.save("temp_channels", data)
    
    def get_temp_voice(self) -> Dict:
        return self.get("temp_voice")
    
    def save_temp_voice(self, data: Dict):
        self.save("temp_voice", data)
    
    def get_ai_chats(self) -> Dict:
        return self.get("ai_chats")
    
    def save_ai_chats(self, data: Dict):
        self.save("ai_chats", data)


# Единый экземпляр
db = DataManager()
