"""
Сервис для работы с ролями.
Использует ConfigManager для получения ID ролей.
"""

import discord

from services.base import BaseService
from utils.safe import safe_get_role, safe_get_channel
from utils.logging import log_exc
from core.constants import GAME_COLORS


class RoleService(BaseService):
    """Управление ролями пользователей"""
    
    async def assign_newbie_role(self, member: discord.Member) -> bool:
        """Выдать роль новичка"""
        try:
            role = await safe_get_role(member.guild, "newbie", create_if_missing=True)
            if role and role not in member.roles:
                await member.add_roles(role)
                return True
            return False
        except Exception as e:
            log_exc("Ошибка выдачи роли новичка", e)
            return False
    
    async def remove_newbie_role(self, member: discord.Member) -> bool:
        """Снять роль новичка"""
        try:
            role = await safe_get_role(member.guild, "newbie", create_if_missing=False)
            if role and role in member.roles:
                await member.remove_roles(role)
                return True
            return False
        except Exception as e:
            log_exc("Ошибка снятия роли новичка", e)
            return False
    
    async def assign_main_role(self, member: discord.Member) -> bool:
        """Выдать основную роль"""
        try:
            role = await safe_get_role(member.guild, "main", create_if_missing=True)
            if role and role not in member.roles:
                await member.add_roles(role)
                return True
            return False
        except Exception as e:
            log_exc("Ошибка выдачи основной роли", e)
            return False
    
    async def assign_gender_role(self, member: discord.Member, gender: str) -> bool:
        """
        Выдать гендерную роль.
        gender: 'male' или 'female' или 'other'
        """
        try:
            gender_config = self.config.get_role("gender")
            if gender not in gender_config:
                return False
            
            role_data = gender_config[gender]
            role_name = role_data.get("name", gender)
            
            # Создаём роль если нет
            existing = discord.utils.get(member.guild.roles, name=role_name)
            if not existing:
                from discord import Color
                color_hex = role_data.get("color", "#95A5A6").lstrip("#")
                color = Color(int(color_hex, 16))
                existing = await member.guild.create_role(
                    name=role_name,
                    color=color,
                    mentionable=True,
                    reason="Гендерная роль"
                )
                # Сохраняем ID
                self.config.set_role_id(f"gender_{gender}", existing.id)
            
            # Удаляем противоположные роли
            opposite = {
                "male": ["female", "other"],
                "female": ["male", "other"],
                "other": ["male", "female"]
            }
            for opp_key in opposite.get(gender, []):
                opp_data = gender_config.get(opp_key, {})
                opp_name = opp_data.get("name", opp_key)
                opp_role = discord.utils.get(member.guild.roles, name=opp_name)
                if opp_role and opp_role in member.roles:
                    await member.remove_roles(opp_role)
            
            # Выдаём роль
            if existing not in member.roles:
                await member.add_roles(existing)
                return True
            return False
        except Exception as e:
            log_exc("Ошибка выдачи гендерной роли", e)
            return False
    
    async def assign_age_role(self, member: discord.Member, age_key: str) -> bool:
        """
        Выдать возрастную роль.
        age_key: 'Меньше 16', '16-17', '18-24', '25-29', '30+'
        """
        try:
            age_config = self.config.get_role("age")
            if age_key not in age_config:
                return False
            
            role_data = age_config[age_key]
            role_name = age_key
            
            # Создаём роль если нет
            existing = discord.utils.get(member.guild.roles, name=role_name)
            if not existing:
                from discord import Color
                color_hex = role_data.get("color", "#95A5A6").lstrip("#")
                color = Color(int(color_hex, 16))
                existing = await member.guild.create_role(
                    name=role_name,
                    color=color,
                    mentionable=True,
                    reason="Возрастная роль"
                )
                self.config.set_role_id(f"age_{age_key}", existing.id)
            
            # Удаляем другие возрастные роли
            for other_key in age_config.keys():
                if other_key != age_key:
                    other_role = discord.utils.get(member.guild.roles, name=other_key)
                    if other_role and other_role in member.roles:
                        await member.remove_roles(other_role)
            
            # Выдаём роль
            if existing not in member.roles:
                await member.add_roles(existing)
                return True
            return False
        except Exception as e:
            log_exc("Ошибка выдачи возрастной роли", e)
            return False
    
    async def assign_game_roles(self, member: discord.Member, games: list) -> int:
        """Выдать игровые роли"""
        assigned = 0
        try:
            # Удаляем старые игровые роли
            games_list = self.config.get_setting("games_list", [])
            for game in games_list:
                old_role = discord.utils.get(member.guild.roles, name=game.get("name", ""))
                if old_role and old_role in member.roles and game.get("name") not in games:
                    await member.remove_roles(old_role)
            
            # Выдаём новые
            for i, game_name in enumerate(games):
                color = GAME_COLORS[i % len(GAME_COLORS)]
                role = discord.utils.get(member.guild.roles, name=game_name)
                if not role:
                    role = await member.guild.create_role(
                        name=game_name,
                        color=color,
                        mentionable=True,
                        reason="Игровая роль"
                    )
                if role not in member.roles:
                    await member.add_roles(role)
                    assigned += 1
            return assigned
        except Exception as e:
            log_exc("Ошибка выдачи игровых ролей", e)
            return assigned
