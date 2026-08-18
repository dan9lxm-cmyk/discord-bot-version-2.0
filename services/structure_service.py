"""
Сервис для управления структурой сервера.
Переименовывает каналы, а не пересоздаёт их.
"""

import discord
from typing import Dict, List, Optional

from services.base import BaseService
from utils.safe import safe_get_channel, safe_rename_channel, safe_get_role
from utils.logging import log_exc
from config.defaults import DEFAULT_CHANNELS, DEFAULT_ROLES


class StructureService(BaseService):
    """Управление структурой сервера"""
    
    # Шаблоны структур
    TEMPLATES = {
        "neutral": {
            "name": "Нейтральный (общение + игры)",
            "categories": [
                {"key": "category_welcome", "name": "🏠 ВХОДНАЯ ЗОНА", "channels": ["welcome", "role_change", "greeting"]},
                {"key": "category_chat", "name": "💬 ОБЩЕНИЕ", "channels": ["general", "bots", "media", "music"]},
                {"key": "category_games", "name": "🎮 ИГРЫ", "channels": ["lfg", "games"]},
                {"key": "category_media", "name": "🎬 ТВОРЧЕСТВО И МЕДИА", "channels": ["cinema", "art", "books"]},
                {"key": "category_admin", "name": "🏛️ СЛУЖЕБНАЯ", "channels": ["archive", "modlog", "alt_check"]}
            ],
            "voice": ["voice_main", "voice_music", "voice_afk", "voice_game_1", "voice_game_2", "voice_hub"]
        },
        "gaming": {
            "name": "Игровой (акцент на игры)",
            "categories": [
                {"key": "category_welcome", "name": "🏠 ВХОДНАЯ ЗОНА", "channels": ["welcome", "role_change", "greeting"]},
                {"key": "category_games", "name": "🎮 ИГРОВЫЕ КЛАНЫ", "channels": ["lfg", "games", "cs2", "dota", "rust"]},
                {"key": "category_chat", "name": "💬 ОБЩЕНИЕ", "channels": ["general", "bots", "media"]}
            ],
            "voice": ["voice_main", "voice_music", "voice_game_1", "voice_game_2", "voice_game_3", "voice_hub"]
        },
        "minimal": {
            "name": "Минималистичный (только общение)",
            "categories": [
                {"key": "category_welcome", "name": "🏠 ВХОД", "channels": ["welcome", "role_change"]},
                {"key": "category_chat", "name": "💬 ОБЩЕНИЕ", "channels": ["general", "bots", "media"]}
            ],
            "voice": ["voice_main", "voice_hub"]
        }
    }
    
    async def apply_template(self, guild: discord.Guild, template_name: str) -> Dict[str, List[str]]:
        """
        Применить шаблон структуры.
        Переименовывает существующие каналы, создаёт недостающие.
        """
        result = {"renamed": [], "created": [], "errors": []}
        
        if template_name not in self.TEMPLATES:
            result["errors"].append(f"Шаблон {template_name} не найден")
            return result
        
        template = self.TEMPLATES[template_name]
        
        try:
            # 1. Категории
            for cat_data in template.get("categories", []):
                cat_key = cat_data.get("key")
                cat_name = cat_data.get("name")
                
                category = await safe_get_channel(guild, cat_key, create_if_missing=True)
                if category:
                    if category.name != cat_name:
                        try:
                            await category.edit(name=cat_name)
                            result["renamed"].append(f"Категория: {cat_name}")
                        except Exception as e:
                            result["errors"].append(f"Ошибка переименования категории {cat_name}: {e}")
                    else:
                        result["created"].append(f"Категория уже существует: {cat_name}")
                
                # 2. Каналы в категории
                for channel_key in cat_data.get("channels", []):
                    await self._apply_channel(guild, channel_key, result)
            
            # 3. Голосовые каналы
            for voice_key in template.get("voice", []):
                await self._apply_channel(guild, voice_key, result)
            
            # Сохраняем выбранный шаблон
            self.config.set_structure_template(template_name)
            
        except Exception as e:
            log_exc("Ошибка применения шаблона структуры", e)
            result["errors"].append(str(e))
        
        return result
    
    async def _apply_channel(self, guild: discord.Guild, key: str, result: Dict):
        """Применить один канал"""
        try:
            entry = self.config.get_channel(key)
            if not entry:
                result["errors"].append(f"Канал {key} не найден в конфиге")
                return
            
            # Пробуем получить существующий
            channel = await safe_get_channel(guild, key, create_if_missing=False)
            
            if channel:
                # Проверяем название
                expected_name = entry.get("name", key)
                if channel.name != expected_name:
                    try:
                        await channel.edit(name=expected_name)
                        result["renamed"].append(f"Канал: {expected_name}")
                    except Exception as e:
                        result["errors"].append(f"Ошибка переименования канала {key}: {e}")
                else:
                    result["renamed"].append(f"Канал уже существует: {expected_name}")
            else:
                # Создаём новый
                new_channel = await safe_get_channel(guild, key, create_if_missing=True)
                if new_channel:
                    result["created"].append(f"Канал создан: {new_channel.name}")
                else:
                    result["errors"].append(f"Не удалось создать канал {key}")
        except Exception as e:
            log_exc(f"Ошибка применения канала {key}", e)
            result["errors"].append(f"Ошибка канала {key}: {e}")
    
    async def rename_channel(self, guild: discord.Guild, key: str, new_name: str) -> bool:
        """Переименовать конкретный канал"""
        return await safe_rename_channel(guild, key, new_name)
    
    def get_template_list(self) -> List[Dict]:
        """Список доступных шаблонов"""
        return [
            {"key": key, "name": data["name"]}
            for key, data in self.TEMPLATES.items()
        ]
    
    def get_current_template(self) -> str:
        """Текущий шаблон"""
        return self.config.get_structure_template()
