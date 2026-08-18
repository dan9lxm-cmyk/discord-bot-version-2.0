"""
Сервис для анти-альт системы.
"""

import re
import random
import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Tuple

import discord

from services.base import BaseService
from core.database import db
from utils.logging import log_exc
from utils.safe import safe_get_channel, safe_get_role
from utils.formatters import days_between, timestamp_alt, is_default_avatar


class AltService(BaseService):
    """Анти-альт система"""
    
    def __init__(self):
        super().__init__()
        self.quarantine_threshold = 70
        self.verify_hours = 24
        self.burst_window = 600  # 10 минут
        self.burst_threshold = 5
        self.cluster_hours = 24
        self.behavior_minutes = 30
        self.auto_kick = False
        self.quarantine_role_name = "🕵️・Проверка"
    
    # =====================================================================
    # ОЦЕНКА РИСКА
    # =====================================================================
    
    def evaluate_risk(self, member: discord.Member) -> Dict:
        """Оценить риск альт-аккаунта"""
        score = 0
        reasons = []
        
        # Возраст аккаунта
        account_days = days_between(member.created_at, datetime.now().astimezone())
        if account_days is not None:
            if account_days < 3:
                score += 35
                reasons.append("Аккаунт создан менее 3 дней назад")
            elif account_days < 7:
                score += 25
                reasons.append("Аккаунт создан менее 7 дней назад")
            elif account_days < 30:
                score += 15
                reasons.append("Аккаунт создан менее 30 дней назад")
            elif account_days < 90:
                score += 5
                reasons.append("Аккаунт моложе 90 дней")
        
        # Время на сервере
        join_days = days_between(member.joined_at, datetime.now().astimezone())
        if join_days is not None:
            if join_days < 0.5:
                score += 25
                reasons.append("Участник зашёл менее 12 часов назад")
            elif join_days < 1:
                score += 20
                reasons.append("Участник зашёл менее 1 дня назад")
            elif join_days < 3:
                score += 10
                reasons.append("На сервере менее 3 дней")
            elif join_days < 7:
                score += 5
                reasons.append("На сервере менее 7 дней")
        
        # Аватар
        if is_default_avatar(member):
            score += 10
            reasons.append("Стандартный аватар")
        
        # Роли
        roles = [r for r in member.roles if r.name != "@everyone"]
        if len(roles) == 0:
            score += 10
            reasons.append("Нет ролей")
        
        # Имя с числами
        if re.search(r"\d{4,}$", member.name):
            score += 5
            reasons.append("Имя заканчивается длинным числом")
        
        # Быстрый вход
        if member.joined_at and member.created_at:
            if (member.joined_at - member.created_at).total_seconds() < 600:
                score += 20
                reasons.append("Зашёл сразу после создания")
        
        score = max(0, min(100, score))
        
        if score >= 70:
            level = "🔴 Высокий"
            color = discord.Color.red()
            recommendation = "Рекомендуется ручная проверка"
        elif score >= 40:
            level = "🟡 Средний"
            color = discord.Color.orange()
            recommendation = "Стоит понаблюдать"
        else:
            level = "🟢 Низкий"
            color = discord.Color.green()
            recommendation = "Признаков альт-аккаунта мало"
        
        return {
            "score": score,
            "level": level,
            "color": color,
            "reasons": reasons or ["Явных признаков не найдено"],
            "recommendation": recommendation,
            "account_days": account_days,
            "join_days": join_days,
            "checked_at": datetime.now().isoformat()
        }
    
    # =====================================================================
    # КАРАНТИН И ВЕРИФИКАЦИЯ
    # =====================================================================
    
    async def get_quarantine_role(self, guild: discord.Guild) -> Optional[discord.Role]:
        """Получить или создать роль карантина"""
        role = discord.utils.get(guild.roles, name=self.quarantine_role_name)
        if role:
            return role
        
        try:
            role = await guild.create_role(
                name=self.quarantine_role_name,
                color=discord.Color.red(),
                mentionable=False,
                reason="Анти-альт: карантин"
            )
            return role
        except Exception as e:
            log_exc("Ошибка создания роли карантина", e)
            return None
    
    async def send_verification(self, member: discord.Member) -> bool:
        """Отправить верификацию в ЛС"""
        a = random.randint(2, 9)
        b = random.randint(2, 9)
        correct = a + b
        answers = sorted({correct, correct + random.randint(1, 3), correct - random.randint(1, 3)})
        while len(answers) < 3:
            answers = sorted(set(answers) | {correct + random.randint(4, 9)})
        
        # Сохраняем капчу
        data = db.get_alt_defense()
        gdata = data.setdefault("guilds", {}).setdefault(str(member.guild.id), {})
        mdata = gdata.setdefault("members", {}).setdefault(str(member.id), {})
        mdata["verify_correct"] = correct
        mdata["verify_answers"] = answers
        mdata["verify_attempts"] = 0
        db.save_alt_defense(data)
        
        # Отправляем сообщение
        embed = discord.Embed(
            title="🕵️ Проверка на альт-аккаунт",
            description=f"Привет! Система сочла твой аккаунт подозрительным.\n"
                        f"Чтобы получить доступ к серверу, реши пример: **{a} + {b}**\n"
                        f"и напиши ответ в этот чат.\n"
                        f"Даётся {self.verify_hours} ч.",
            color=discord.Color.orange()
        )
        
        try:
            await member.send(embed=embed)
            return True
        except discord.Forbidden:
            return False
    
    async def mark_verified(self, user_id: int, guild_id: int):
        """Отметить пользователя как верифицированного"""
        data = db.get_alt_defense()
        gdata = data.get("guilds", {}).get(str(guild_id), {})
        mdata = gdata.get("members", {}).get(str(user_id), {})
        
        if mdata:
            mdata["verified"] = True
            mdata["quarantined"] = False
            db.save_alt_defense(data)
            
            # Снимаем роль карантина
            guild = self.bot.get_guild(guild_id)
            if guild:
                role = discord.utils.get(guild.roles, name=self.quarantine_role_name)
                member = guild.get_member(user_id)
                if role and member and role in member.roles:
                    await member.remove_roles(role, reason="Анти-альт: верифицирован")
    
    # =====================================================================
    # ПРОВЕРКА ПРИ ВХОДЕ
    # =====================================================================
    
    async def on_member_join(self, member: discord.Member):
        """Обработка входа нового участника"""
        if member.bot:
            return
        
        guild = member.guild
        score_data = self.evaluate_risk(member)
        score = score_data["score"]
        
        # Сохраняем данные
        data = db.get_alt_defense()
        gdata = data.setdefault("guilds", {}).setdefault(str(guild.id), {})
        members = gdata.setdefault("members", {})
        members[str(member.id)] = {
            "name": member.name,
            "joined_ts": datetime.now().timestamp(),
            "created_ts": member.created_at.timestamp(),
            "score": score,
            "flags": score_data["reasons"][:5],
            "messages": 0,
            "quarantined": False,
            "verified": False
        }
        db.save_alt_defense(data)
        
        # Карантин
        if score >= self.quarantine_threshold:
            role = await self.get_quarantine_role(guild)
            if role:
                await member.add_roles(role, reason="Анти-альт: высокий риск")
                
                # Отправляем верификацию
                sent = await self.send_verification(member)
                if not sent:
                    # ЛС закрыты — уведомляем модераторов
                    channel = await safe_get_channel(guild, "alt_check", create_if_missing=True)
                    if channel:
                        await channel.send(f"⚠️ <@{member.id}>: ЛС закрыты, верификация не доставлена.")
                
                # Обновляем статус
                data = db.get_alt_defense()
                gdata = data.setdefault("guilds", {}).setdefault(str(guild.id), {})
                mdata = gdata.setdefault("members", {}).setdefault(str(member.id), {})
                mdata["quarantined"] = True
                mdata["verify_sent_at"] = datetime.now().timestamp()
                db.save_alt_defense(data)
