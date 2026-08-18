"""
Декораторы для проверки прав.
"""

from functools import wraps
import discord
from discord.ext import commands

from config.manager import config


def admin_only(func):
    """Только для администраторов сервера"""
    @wraps(func)
    async def wrapper(ctx: commands.Context, *args, **kwargs):
        if not ctx.guild:
            await ctx.send("❌ Команда работает только на сервере.")
            return
        if not ctx.author.guild_permissions.administrator:
            await ctx.send("❌ Нет прав! Доступно только администраторам.")
            return
        return await func(ctx, *args, **kwargs)
    return wrapper


def moderator_only(func):
    """Для модераторов и администраторов"""
    @wraps(func)
    async def wrapper(ctx: commands.Context, *args, **kwargs):
        if not ctx.guild:
            await ctx.send("❌ Команда работает только на сервере.")
            return
        if not (ctx.author.guild_permissions.administrator or 
                getattr(ctx.author.guild_permissions, "moderate_members", False)):
            await ctx.send("❌ Нет прав! Доступно только модераторам и администраторам.")
            return
        return await func(ctx, *args, **kwargs)
    return wrapper


def has_role(role_key: str):
    """Проверяет, есть ли у пользователя конкретная роль (по ключу из конфига)"""
    def decorator(func):
        @wraps(func)
        async def wrapper(ctx: commands.Context, *args, **kwargs):
            if not ctx.guild:
                await ctx.send("❌ Команда работает только на сервере.")
                return
            
            role_id = config.get_role_id(role_key)
            if not role_id:
                await ctx.send("❌ Роль для этой команды не настроена. Обратитесь к администратору.")
                return
            
            role = ctx.guild.get_role(role_id)
            if not role:
                await ctx.send("❌ Роль для этой команды не найдена. Обратитесь к администратору.")
                return
            
            if role not in ctx.author.roles:
                await ctx.send(f"❌ У вас нет роли **{role.name}** для использования этой команды.")
                return
            
            return await func(ctx, *args, **kwargs)
        return wrapper
    return decorator


def is_staff(user: discord.Member) -> bool:
    """Проверяет, является ли пользователь администратором или модератором"""
    if not user.guild:
        return False
    return user.guild_permissions.administrator or getattr(user.guild_permissions, "moderate_members", False)


def is_mentor(user: discord.Member) -> bool:
    """Проверяет, есть ли у пользователя роль наставника"""
    if not user.guild:
        return False
    mentor_id = config.get_role_id("mentor")
    if not mentor_id:
        return False
    role = user.guild.get_role(mentor_id)
    return role is not None and role in user.roles
