"""
Команды для анкет знакомств и чатов.
"""

import re
from datetime import datetime

import discord
from discord.ext import commands

from core.constants import C, DIV
from utils.embed_builder import nice_embed
from utils.permissions import admin_only, moderator_only
from services.application_service import ApplicationService
from services.chat_service import ChatService
from services.role_service import RoleService
from views.dating import ChatButtons, ModerationButtons


class DatingCog(commands.Cog):
    """Анкеты знакомств и чаты"""
    
    def __init__(self, bot):
        self.bot = bot
        self.app_service = ApplicationService()
        self.chat_service = ChatService()
        self.role_service = RoleService()
    
    # =====================================================================
    # ПОИСК АНКЕТ
    # =====================================================================
    
    @commands.hybrid_command(name='find')
    async def find_cmd(self, ctx: commands.Context, *, query: str = None):
        """Поиск анкет по тексту"""
        if not ctx.guild:
            return
        
        data = self.app_service.get_applications()
        q = (query or "").lower()
        results = []
        
        for app_id, app in data.items():
            c = app.get("content", {})
            blob = " ".join(str(v) for v in c.values()).lower()
            if not q or q in blob:
                results.append((app_id, app))
        
        if not results:
            await ctx.send("📭 Ничего не найдено.")
            return
        
        # Ищем канал знакомств
        dating_channel = await self.config.safe_get_channel(ctx.guild, "dating", create_if_missing=False)
        
        embed = nice_embed(
            "🔍 Поиск анкет",
            f"Найдено: **{len(results)}**",
            color=C.BLUE
        )
        
        for app_id, app in results[:8]:
            c = app.get("content", {})
            link = ""
            if app.get("message_id") and dating_channel:
                link = f"\n🔗 [Открыть анкету](https://discord.com/channels/{ctx.guild.id}/{dating_channel.id}/{app['message_id']})"
            embed.add_field(
                name=f"🌙 {c.get('Имя', '?')}, {c.get('Возраст', '?')}",
                value=f"🌸 {c.get('Кого ищу', '?')[:80]}\n💫 {c.get('О себе', '?')[:80]}{link}",
                inline=False
            )
        
        await ctx.send(embed=embed)
    
    # =====================================================================
    # СПИСОК ЧАТОВ
    # =====================================================================
    
    @commands.hybrid_command(name='list_chats')
    async def list_chats(self, ctx: commands.Context):
        """Показать активные диалоги"""
        if not ctx.guild:
            return
        
        user_chats = self.chat_service.get_active_chats_for_user(str(ctx.author.id))
        if not user_chats:
            await ctx.send("📭 У вас нет активных диалогов.")
            return
        
        embed = nice_embed(
            "💬 Ваши активные диалоги",
            f"Всего: {len(user_chats)}",
            color=C.BLUE
        )
        
        for i, (chat_id, chat) in enumerate(user_chats[:10], 1):
            other_user_id = chat.get("from_user_id") if str(chat.get("to_user_id")) == str(ctx.author.id) else chat.get("to_user_id")
            try:
                other_user = await self.bot.fetch_user(int(other_user_id))
                username = other_user.name if other_user else "Неизвестно"
            except:
                username = "Неизвестно"
            
            channel_id = chat.get("channel_id")
            channel_info = ""
            if channel_id:
                channel = self.bot.get_channel(int(channel_id))
                channel_info = f"**Канал:** {channel.mention}" if channel else "**Канал:** удален"
            
            embed.add_field(
                name=f"📌 Диалог #{i}",
                value=f"**Собеседник:** {username}\n**Режим:** {'Анонимный' if chat.get('is_anonymous') else 'Открытый'}\n{channel_info}\n**Сообщений:** {len(chat.get('messages', []))}",
                inline=False
            )
        
        await ctx.send(embed=embed)
    
    # =====================================================================
    # ЗАВЕРШЕНИЕ ЧАТА
    # =====================================================================
    
    @commands.hybrid_command(name='clear_chat')
    async def clear_chat(self, ctx: commands.Context, application_id: str = None):
        """Завершить диалог по ID заявки"""
        if not ctx.guild or not application_id:
            await ctx.send("❌ Укажите ID заявки!")
            return
        
        active_chats = self.chat_service.get_active_chats()
        chat = None
        chat_id = None
        
        for cid, c in active_chats.items():
            if c.get("is_active", False):
                users = {c.get("from_user_id"), c.get("to_user_id")}
                if str(ctx.author.id) in users and c.get("application_id") == application_id:
                    chat_id, chat = cid, c
                    break
        
        if not chat:
            await ctx.send("❌ Диалог не найден или вы не участник!")
            return
        
        channel_id = chat.get("channel_id")
        if channel_id:
            channel = self.bot.get_channel(int(channel_id))
            if channel:
                # Завершаем чат
                await self._close_chat(channel, chat_id, chat)
                await ctx.send("✅ Диалог завершен!")
    
    async def _close_chat(self, channel, chat_id, chat):
        """Закрыть чат и удалить канал"""
        try:
            # Архивация
            self.chat_service.archive_chat(chat_id, channel)
            self.chat_service.end_chat(chat_id)
            
            # Удаляем канал
            await channel.delete(reason="Чат завершен")
        except Exception as e:
            from utils.logging import log_exc
            log_exc("Ошибка закрытия чата", e)
    
    # =====================================================================
    # БЛОКИРОВКИ
    # =====================================================================
    
    @commands.hybrid_command(name='block')
    async def block_cmd(self, ctx: commands.Context, user_id: str = None):
        """Заблокировать пользователя"""
        if not ctx.guild or not user_id:
            await ctx.send("❌ Укажите ID!")
            return
        
        try:
            user_to_block = int(user_id)
        except ValueError:
            await ctx.send("❌ Некорректный ID!")
            return
        
        if str(ctx.author.id) == user_id:
            await ctx.send("❌ Нельзя заблокировать себя!")
            return
        
        from core.database import db
        data = db.get_blocked_users()
        if str(ctx.author.id) not in data["blocked"]:
            data["blocked"][str(ctx.author.id)] = []
        
        if str(user_to_block) in data["blocked"][str(ctx.author.id)]:
            await ctx.send("❌ Уже заблокирован!")
            return
        
        data["blocked"][str(ctx.author.id)].append(str(user_to_block))
        db.save_blocked_users(data)
        await ctx.send(f"✅ Пользователь <@{user_id}> заблокирован!")
    
    @commands.hybrid_command(name='unblock')
    async def unblock_cmd(self, ctx: commands.Context, user_id: str = None):
        """Разблокировать пользователя"""
        if not ctx.guild or not user_id:
            await ctx.send("❌ Укажите ID!")
            return
        
        try:
            user_to_unblock = int(user_id)
        except ValueError:
            await ctx.send("❌ Некорректный ID!")
            return
        
        from core.database import db
        data = db.get_blocked_users()
        
        if str(ctx.author.id) in data["blocked"] and str(user_to_unblock) in data["blocked"][str(ctx.author.id)]:
            data["blocked"][str(ctx.author.id)].remove(str(user_to_unblock))
            db.save_blocked_users(data)
            await ctx.send(f"✅ Пользователь <@{user_id}> разблокирован!")
        else:
            await ctx.send("❌ Не был заблокирован!")
    
    @commands.hybrid_command(name='blocked')
    async def blocked_list(self, ctx: commands.Context):
        """Список заблокированных пользователей"""
        if not ctx.guild:
            return
        
        from core.database import db
        data = db.get_blocked_users()
        blocked = data["blocked"].get(str(ctx.author.id), [])
        
        if not blocked:
            await ctx.send("📭 Нет заблокированных.")
            return
        
        embed = nice_embed(
            "🚫 Заблокированные",
            f"Всего: {len(blocked)}",
            color=C.RED
        )
        embed.add_field(
            name="📋 Список",
            value="\n".join([f"• <@{uid}>" for uid in blocked]),
            inline=False
        )
        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(DatingCog(bot))
