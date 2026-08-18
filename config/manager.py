"""

ConfigManager — безопасная работа с настройками сервера.

Все изменения сохраняются в server_config.json.

При переименовании каналов ID остаются теми же.

"""



import json

import os

from typing import Optional, Dict, Any, Union

import discord



from .defaults import DEFAULT_CONFIG, DEFAULT_CHANNELS, DEFAULT_ROLES, DEFAULT_SETTINGS



DATA_DIR = os.environ.get("DATA_DIR", "data")

CONFIG_FILE = os.path.join(DATA_DIR, "server_config.json")





class ConfigManager:

    """Управление конфигурацией сервера"""

    

    def __init__(self):

        self._config = None

        self._load()

    

    def _load(self):

        """Загружает конфиг из файла или создаёт дефолтный"""

        try:

            if os.path.exists(CONFIG_FILE):

                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:

                    self._config = json.load(f)

                # Проверяем, что все ключи есть

                self._ensure_defaults()

            else:

                self._config = DEFAULT_CONFIG.copy()

                self._save()

        except Exception as e:

            print(f"❌ Ошибка загрузки конфига: {e}")

            self._config = DEFAULT_CONFIG.copy()

    

    def _ensure_defaults(self):

        """Добавляет отсутствующие ключи из дефолтов"""

        changed = False

        

        # Каналы

        for key, value in DEFAULT_CHANNELS.items():

            if key not in self._config.get("channels", {}):

                self._config.setdefault("channels", {})[key] = value

                changed = True

        

        # Роли

        for key, value in DEFAULT_ROLES.items():

            if key not in self._config.get("roles", {}):

                self._config.setdefault("roles", {})[key] = value

                changed = True

        

        # Настройки

        for key, value in DEFAULT_SETTINGS.items():

            if key not in self._config.get("settings", {}):

                self._config.setdefault("settings", {})[key] = value

                changed = True

        

        if changed:

            self._save()

    

    def _save(self):

        """Сохраняет конфиг в файл"""

        try:

            os.makedirs(DATA_DIR, exist_ok=True)

            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:

                json.dump(self._config, f, ensure_ascii=False, indent=2)

        except Exception as e:

            print(f"❌ Ошибка сохранения конфига: {e}")

    

    # =====================================================================

    # РАБОТА С КАНАЛАМИ

    # =====================================================================

    

    def get_channel(self, key: str) -> dict:

        """Возвращает запись канала по ключу"""

        return self._config.get("channels", {}).get(key, {})

    

    def get_channel_name(self, key: str) -> str:

        """Возвращает название канала"""

        return self._config.get("channels", {}).get(key, {}).get("name", "")

    

    def get_channel_id(self, key: str) -> Optional[int]:

        """Возвращает ID канала (если сохранён)"""

        return self._config.get("channels", {}).get(key, {}).get("id")

    

    def set_channel_name(self, key: str, name: str):

        """Обновляет название канала (не ID!)"""

        self._config.setdefault("channels", {})

        self._config["channels"].setdefault(key, {})["name"] = name

        self._save()

    

    def set_channel_id(self, key: str, channel_id: int):

        """Сохраняет ID канала после создания/обнаружения"""

        self._config.setdefault("channels", {})

        self._config["channels"].setdefault(key, {})["id"] = channel_id

        self._save()

    

    def safe_get_channel(self, guild: discord.Guild, key: str, create_if_missing: bool = True) -> Optional[discord.abc.GuildChannel]:

        """

        БЕЗОПАСНО получает канал:

        1. Ищет по ID из конфига

        2. Если не найден — ищет по имени

        3. Если не найден и create_if_missing=True — создаёт новый

        4. Всегда обновляет ID в конфиге

        """

        entry = self.get_channel(key)

        channel = None

        

        # 1. По ID

        if entry.get("id"):

            channel = guild.get_channel(entry["id"])

            if channel:

                # Проверяем, не переименовали ли канал вручную

                if channel.name != entry.get("name"):

                    # Обновляем название в конфиге

                    self.set_channel_name(key, channel.name)

                return channel

        

        # 2. По имени

        channel = discord.utils.get(guild.channels, name=entry.get("name", ""))

        if channel:

            self.set_channel_id(key, channel.id)

            return channel

        

        # 3. Создаём новый (если разрешено)

        if create_if_missing:

            channel = self._create_channel(guild, key)

            if channel:

                self.set_channel_id(key, channel.id)

                return channel

        

        return None

    

    def _create_channel(self, guild: discord.Guild, key: str) -> Optional[discord.abc.GuildChannel]:

        """Создаёт канал по ключу из дефолтов"""

        entry = self.get_channel(key)

        name = entry.get("name", key)

        channel_type = entry.get("type", "text")

        

        try:

            # Ищем категорию по ключу category_*

            category_key = f"category_{key}"

            category = None

            if category_key in self._config.get("channels", {}):

                category = self.safe_get_channel(guild, category_key, create_if_missing=False)

            

            if channel_type == "voice":

                return guild.create_voice_channel(name, category=category)

            elif channel_type == "category":

                return guild.create_category(name)

            else:

                overwrites = {

                    guild.default_role: discord.PermissionOverwrite(view_channel=True, send_messages=True)

                }

                return guild.create_text_channel(name, category=category, overwrites=overwrites)

        except Exception as e:

            print(f"❌ Ошибка создания канала {key}: {e}")

            return None

    

    async def rename_channel(self, guild: discord.Guild, key: str, new_name: str) -> bool:

        """

        ПЕРЕИМЕНОВЫВАЕТ канал, а не пересоздаёт.

        ID остаётся тем же — ничего не ломается.

        """

        channel = self.safe_get_channel(guild, key, create_if_missing=False)

        if not channel:

            return False

    

        try:

            await channel.edit(name=new_name)

            self.set_channel_name(key, new_name)

            return True

        except Exception as e:

            print(f"❌ Ошибка переименования канала {key}: {e}")

            return False

    

    # =====================================================================

    # РАБОТА С РОЛЯМИ

    # =====================================================================

    

    def get_role(self, key: str) -> dict:

        """Возвращает запись роли по ключу"""

        return self._config.get("roles", {}).get(key, {})

    

    def get_role_name(self, key: str) -> str:

        """Возвращает название роли"""

        return self._config.get("roles", {}).get(key, {}).get("name", "")

    

    def get_role_id(self, key: str) -> Optional[int]:

        """Возвращает ID роли"""

        return self._config.get("roles", {}).get(key, {}).get("id")

    

    def get_role_color(self, key: str) -> str:

        """Возвращает цвет роли в HEX"""

        return self._config.get("roles", {}).get(key, {}).get("color", "#95A5A6")

    

    def set_role_id(self, key: str, role_id: int):

        self._config.setdefault("roles", {})

        self._config["roles"].setdefault(key, {})["id"] = role_id

        self._save()

    

    def set_role_name(self, key: str, name: str):

        self._config.setdefault("roles", {})

        self._config["roles"].setdefault(key, {})["name"] = name

        self._save()

    

    def set_role_color(self, key: str, color_hex: str):

        self._config.setdefault("roles", {})

        self._config["roles"].setdefault(key, {})["color"] = color_hex

        self._save()

    

    def set_role_emoji(self, key: str, emoji: str):

        """Для возрастных и гендерных ролей"""

        self._config.setdefault("roles", {})

        if key in self._config["roles"].get("age", {}):

            self._config["roles"]["age"].setdefault(key, {})["emoji"] = emoji

        elif key in self._config["roles"].get("gender", {}):

            self._config["roles"]["gender"].setdefault(key, {})["emoji"] = emoji

        self._save()

    

    def safe_get_role(self, guild: discord.Guild, key: str, create_if_missing: bool = True) -> Optional[discord.Role]:

        """БЕЗОПАСНО получает роль"""

        entry = self.get_role(key)

        role = None

        

        # 1. По ID

        if entry.get("id"):

            role = guild.get_role(entry["id"])

            if role:

                return role

        

        # 2. По имени

        role = discord.utils.get(guild.roles, name=entry.get("name", ""))

        if role:

            self.set_role_id(key, role.id)

            return role

        

        # 3. Создаём новую

        if create_if_missing:

            try:

                from discord import Color

                color_hex = entry.get("color", "#95A5A6").lstrip("#")

                color = Color(int(color_hex, 16))

                role = guild.create_role(

                    name=entry.get("name", key),

                    color=color,

                    mentionable=True,

                    reason="Автоматическое создание роли"

                )

                self.set_role_id(key, role.id)

                return role

            except Exception as e:

                print(f"❌ Ошибка создания роли {key}: {e}")

                return None

        

        return None

    

    async def rename_role(self, guild: discord.Guild, key: str, new_name: str) -> bool:

        """ПЕРЕИМЕНОВЫВАЕТ роль"""

        role = self.safe_get_role(guild, key, create_if_missing=False)

        if not role:

            return False

    

        try:

            await role.edit(name=new_name)

            self.set_role_name(key, new_name)

            return True

        except Exception as e:

            print(f"❌ Ошибка переименования роли {key}: {e}")

            return False

    

    # =====================================================================

    # РАБОТА С НАСТРОЙКАМИ

    # =====================================================================

    

    def get_setting(self, key: str, default=None):

        return self._config.get("settings", {}).get(key, default)

    

    def set_setting(self, key: str, value):

        self._config.setdefault("settings", {})[key] = value

        self._save()

    

    def get_welcome_style(self) -> str:

        return self._config.get("welcome", {}).get("style", "modern")

    

    def set_welcome_style(self, style: str):

        self._config.setdefault("welcome", {})["style"] = style

        self._save()

    

    # =====================================================================

    # СТРУКТУРА

    # =====================================================================

    

    def get_structure_template(self) -> str:

        return self._config.get("structure", {}).get("template", "neutral")

    

    def set_structure_template(self, template: str):

        self._config.setdefault("structure", {})["template"] = template

        self._save()

    

    # =====================================================================

    # ВСПОМОГАТЕЛЬНОЕ

    # =====================================================================

    

    def get_all_channels(self) -> dict:

        return self._config.get("channels", {})

    

    def get_all_roles(self) -> dict:

        return self._config.get("roles", {})

    

    def get_all_settings(self) -> dict:

        return self._config.get("settings", {})

    

    def get_full_config(self) -> dict:

        return self._config.copy()





# Единый экземпляр

config = ConfigManager()

