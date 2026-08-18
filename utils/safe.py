"""
Безопасный поиск каналов, ролей и категорий.
Бот НЕ ПАДАЕТ, если что-то не найдено.
"""

from typing import Optional, Union
import discord


async def safe_get_channel(
    guild: discord.Guild,
    config_key: str,
    create_if_missing: bool = True
) -> Optional[discord.abc.GuildChannel]:
    """
    Безопасно получает канал по ключу из конфига.
    1. По ID
    2. По имени
    3. Создаёт новый (если разрешено)
    """
    from config.manager import config
    
    entry = config.get_channel(config_key)
    channel = None
    
    # 1. По ID
    if entry.get("id"):
        channel = guild.get_channel(entry["id"])
        if channel:
            # Проверяем, не переименовали ли канал вручную
            if channel.name != entry.get("name"):
                config.set_channel_name(config_key, channel.name)
            return channel
    
    # 2. По имени
    channel = discord.utils.get(guild.channels, name=entry.get("name", ""))
    if channel:
        config.set_channel_id(config_key, channel.id)
        return channel
    
    # 3. Создаём новый
    if create_if_missing:
        channel = await _create_channel(guild, config_key)
        if channel:
            config.set_channel_id(config_key, channel.id)
            return channel
    
    return None


async def _create_channel(
    guild: discord.Guild,
    config_key: str
) -> Optional[discord.abc.GuildChannel]:
    """Создаёт канал по ключу из дефолтов"""
    from config.manager import config
    
    entry = config.get_channel(config_key)
    name = entry.get("name", config_key)
    channel_type = entry.get("type", "text")
    
    try:
        # Ищем категорию
        category_key = f"category_{config_key}"
        category = None
        if category_key in config.get_all_channels():
            category = await safe_get_channel(guild, category_key, create_if_missing=False)
        
        if channel_type == "voice":
            return await guild.create_voice_channel(name, category=category)
        elif channel_type == "category":
            return await guild.create_category(name)
        else:
            overwrites = {
                guild.default_role: discord.PermissionOverwrite(view_channel=True, send_messages=True)
            }
            return await guild.create_text_channel(name, category=category, overwrites=overwrites)
    except Exception as e:
        print(f"❌ Ошибка создания канала {config_key}: {e}")
        return None


async def safe_get_role(
    guild: discord.Guild,
    config_key: str,
    create_if_missing: bool = True
) -> Optional[discord.Role]:
    """
    Безопасно получает роль по ключу из конфига.
    1. По ID
    2. По имени
    3. Создаёт новую (если разрешено)
    """
    from config.manager import config
    from discord import Color
    
    entry = config.get_role(config_key)
    role = None
    
    # 1. По ID
    if entry.get("id"):
        role = guild.get_role(entry["id"])
        if role:
            return role
    
    # 2. По имени
    role = discord.utils.get(guild.roles, name=entry.get("name", ""))
    if role:
        config.set_role_id(config_key, role.id)
        return role
    
    # 3. Создаём новую
    if create_if_missing:
        try:
            color_hex = entry.get("color", "#95A5A6").lstrip("#")
            color = Color(int(color_hex, 16))
            role = await guild.create_role(
                name=entry.get("name", config_key),
                color=color,
                mentionable=True,
                reason="Автоматическое создание роли"
            )
            config.set_role_id(config_key, role.id)
            return role
        except Exception as e:
            print(f"❌ Ошибка создания роли {config_key}: {e}")
            return None
    
    return None


async def safe_get_category(
    guild: discord.Guild,
    config_key: str,
    create_if_missing: bool = True
) -> Optional[discord.CategoryChannel]:
    """
    Безопасно получает категорию.
    """
    channel = await safe_get_channel(guild, config_key, create_if_missing)
    if channel and isinstance(channel, discord.CategoryChannel):
        return channel
    return None


async def safe_rename_channel(
    guild: discord.Guild,
    config_key: str,
    new_name: str
) -> bool:
    """
    ПЕРЕИМЕНОВЫВАЕТ канал, а не пересоздаёт.
    ID остаётся тем же — ничего не ломается.
    """
    from config.manager import config
    
    channel = await safe_get_channel(guild, config_key, create_if_missing=False)
    if not channel:
        return False
    
    try:
        await channel.edit(name=new_name)
        config.set_channel_name(config_key, new_name)
        return True
    except Exception as e:
        print(f"❌ Ошибка переименования канала {config_key}: {e}")
        return False


async def safe_rename_role(
    guild: discord.Guild,
    config_key: str,
    new_name: str
) -> bool:
    """
    ПЕРЕИМЕНОВЫВАЕТ роль, а не пересоздаёт.
    ID остаётся тем же — ничего не ломается.
    """
    from config.manager import config
    
    role = await safe_get_role(guild, config_key, create_if_missing=False)
    if not role:
        return False
    
    try:
        await role.edit(name=new_name)
        config.set_role_name(config_key, new_name)
        return True
    except Exception as e:
        print(f"❌ Ошибка переименования роли {config_key}: {e}")
        return False
