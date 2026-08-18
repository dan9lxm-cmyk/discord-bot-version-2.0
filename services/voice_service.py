"""
Сервис для голосового хаба.
"""

import re
from datetime import datetime

import discord

from services.base import BaseService
from core.database import db
from utils.safe import safe_get_channel
from utils.logging import log_exc
from utils.formatters import clean_name


class VoiceService(BaseService):
    """Управление временными голосовыми каналами"""
    
    def __init__(self):
        super().__init__()
        self.hub_name = "➕ Создать комнату"
        self.category_key = "voice_category"
    
    def get_temp_voice(self) -> dict:
        """Получить данные временных каналов"""
        return db.get_temp_voice().get("channels", {})
    
    def save_temp_voice(self, data: dict):
        """Сохранить данные временных каналов"""
        db.save_temp_voice({"channels": data})
    
    async def create_temp_channel(self, member: discord.Member) -> Optional[discord.VoiceChannel]:
        """Создать временный голосовой канал для участника"""
        try:
            guild = member.guild
            
            # Проверяем, есть ли уже канал у участника
            data = self.get_temp_voice()
            for cid, info in list(data.items()):
                if str(info.get("owner_id")) == str(member.id) and info.get("active"):
                    channel = guild.get_channel(int(cid))
                    if channel:
                        return channel
                    else:
                        info["active"] = False
                        self.save_temp_voice(data)
            
            # Создаём новый
            category = await safe_get_channel(guild, self.category_key, create_if_missing=True)
            
            name = clean_name(member.display_name, 24) or "ГС"
            
            overwrites = {
                guild.default_role: discord.PermissionOverwrite(view_channel=False, connect=False),
                guild.me: discord.PermissionOverwrite(
                    view_channel=True, connect=True, manage_channels=True
                ),
                member: discord.PermissionOverwrite(
                    view_channel=True, connect=True, speak=True, manage_channels=True, move_members=True
                )
            }
            
            # Странник и Наставник видят канал
            main_role = await safe_get_channel(guild, "main", create_if_missing=False)
            mentor_role = await safe_get_channel(guild, "mentor", create_if_missing=False)
            
            for role in guild.roles:
                if role.name == main_role or role.id == mentor_role:
                    overwrites[role] = discord.PermissionOverwrite(
                        view_channel=True, connect=True, speak=True
                    )
            
            channel = await guild.create_voice_channel(
                f"🎙・ГС・{name}",
                category=category,
                overwrites=overwrites
            )
            
            # Сохраняем
            data = self.get_temp_voice()
            data[str(channel.id)] = {
                "owner_id": str(member.id),
                "active": True,
                "created_at": datetime.now().isoformat()
            }
            self.save_temp_voice(data)
            
            # Перемещаем участника
            await member.move_to(channel)
            return channel
        except Exception as e:
            log_exc("Ошибка создания ГС-канала", e)
            return None
    
    async def cleanup_empty(self, guild: discord.Guild):
        """Удалить пустые временные каналы"""
        data = self.get_temp_voice()
        for cid, info in list(data.items()):
            if info.get("active"):
                channel = guild.get_channel(int(cid))
                if channel and len(channel.members) == 0:
                    info["active"] = False
                    try:
                        await channel.delete(reason="ГС-канал опустел")
                    except Exception:
                        pass
        self.save_temp_voice(data)
