"""
Кнопки для анкет и чатов.
"""

import re
import random
from datetime import datetime

import discord
from discord.ui import Button, View, Modal, TextInput

from core.constants import C, DIV, NO_PING
from utils.embed_builder import nice_embed, send_mention_embed
from utils.logging import log_exc
from core.database import db
from config.manager import config


class SafeView(View):
    """Безопасная View — перехватывает ошибки"""
    async def on_error(self, interaction, error, item):
        log_exc(f"Ошибка кнопки {getattr(item, 'custom_id', '?')}", error)
        try:
            if interaction.response.is_done():
                await interaction.followup.send("❌ Ошибка! Администрация уведомлена.", ephemeral=True)
            else:
                await interaction.response.send_message("❌ Ошибка! Администрация уведомлена.", ephemeral=True)
        except:
            pass


class ChatButtons(SafeView):
    """Кнопки под анкетой: Начать чат, Редактировать"""
    
    def __init__(self, application_id: str, author_id: str, guild_id: str = None):
        super().__init__(timeout=None)
        self.application_id = application_id
        self.author_id = author_id
        self.guild_id = guild_id
        
        b = Button(label='💬 Начать чат', style=discord.ButtonStyle.success, custom_id=f"app_start:{application_id}")
        b.callback = self.cb_start
        self.add_item(b)
        
        b = Button(label='✏️ Редактировать анкету', style=discord.ButtonStyle.primary, custom_id=f"app_edit:{application_id}")
        b.callback = self.cb_edit
        self.add_item(b)
    
    async def cb_start(self, interaction: discord.Interaction):
        from services.application_service import ApplicationService
        from services.chat_service import ChatService
        
        app_service = ApplicationService()
        chat_service = ChatService()
        
        # Проверка: автор не может начать чат с собой
        if str(interaction.user.id) == str(self.author_id):
            await interaction.response.send_message("❌ Нельзя начать чат с самим собой!", ephemeral=True)
            return
        
        # Проверка: есть ли уже чат
        existing = chat_service.get_active_chat_between_users(self.author_id, str(interaction.user.id))
        if existing[0]:
            channel_id = existing[1].get("channel_id")
            if channel_id:
                channel = interaction.guild.get_channel(int(channel_id))
                if channel:
                    await interaction.response.send_message(f"✅ Вы уже общаетесь! Канал: {channel.mention}", ephemeral=True)
                    return
        
        # Проверка лимита чатов
        app_data = app_service.get_applications().get(self.application_id, {})
        active = app_service.get_active_chats_count(self.application_id)
        max_chats = app_data.get("max_chats", 3)
        
        if active >= max_chats:
            await interaction.response.send_message(f"❌ У автора анкеты лимит чатов ({max_chats}). Попробуйте позже.", ephemeral=True)
            return
        
        # Отправляем запрос владельцу
        try:
            owner = await interaction.client.fetch_user(int(self.author_id))
            if owner:
                embed = nice_embed(
                    "❓ Запрос на начало чата",
                    f"Пользователь {interaction.user.mention} хочет начать с вами чат.\n"
                    f"📊 Активно чатов: {active} из {max_chats}",
                    color=C.GOLD
                )
                view = PermissionRequestView(self.application_id, str(interaction.user.id), self.author_id, str(interaction.guild.id))
                await owner.send(embed=embed, view=view)
                await interaction.response.send_message("📨 Запрос отправлен владельцу анкеты.", ephemeral=True)
        except Exception as e:
            log_exc("Ошибка запроса чата", e)
            await interaction.response.send_message("❌ Не удалось отправить запрос.", ephemeral=True)
    
    async def cb_edit(self, interaction: discord.Interaction):
        if str(interaction.user.id) != str(self.author_id):
            await interaction.response.send_message("❌ Только автор может редактировать!", ephemeral=True)
            return
        
        from services.application_service import ApplicationService
        app_service = ApplicationService()
        app_data = app_service.get_applications().get(self.application_id, {})
        
        if not app_data:
            await interaction.response.send_message("❌ Анкета не найдена!", ephemeral=True)
            return
        
        modal = EditApplicationModal(app_data.get("content", {}), interaction.message, self.author_id, self.application_id)
        await interaction.response.send_modal(modal)


class EditApplicationModal(Modal):
    """Модальное окно редактирования анкеты"""
    
    def __init__(self, data: dict, original_message, user_id: str, application_id: str):
        super().__init__(title="✏️ Редактирование анкеты")
        self.data = data.copy()
        self.original_message = original_message
        self.user_id = user_id
        self.application_id = application_id
        
        self.name_input = TextInput(label="🌙 Имя", default=data.get('Имя', ''), max_length=100)
        self.add_item(self.name_input)
        self.age_input = TextInput(label="🎂 Возраст", default=data.get('Возраст', ''), max_length=20)
        self.add_item(self.age_input)
        self.about_input = TextInput(label="💫 О себе", default=data.get('О себе', ''), style=discord.TextStyle.paragraph, max_length=1000)
        self.add_item(self.about_input)
        self.search_input = TextInput(label="🌸 Кого ищу", default=data.get('Кого ищу', ''), style=discord.TextStyle.paragraph, max_length=500)
        self.add_item(self.search_input)
        self.wish_input = TextInput(label="📜 Пожелание", default=data.get('Пожелание', ''), style=discord.TextStyle.paragraph, max_length=500)
        self.add_item(self.wish_input)
    
    async def on_submit(self, interaction: discord.Interaction):
        from services.application_service import ApplicationService
        app_service = ApplicationService()
        
        self.data['Имя'] = self.name_input.value
        self.data['Возраст'] = self.age_input.value
        self.data['О себе'] = self.about_input.value
        self.data['Кого ищу'] = self.search_input.value
        self.data['Пожелание'] = self.wish_input.value
        
        await interaction.response.defer(ephemeral=True)
        
        # Удаляем старую анкету
        if self.original_message:
            try:
                await self.original_message.delete()
            except:
                pass
        
        # Создаём новую
        app_service.delete_application(self.application_id)
        new_app_id = f"{self.user_id}_{int(datetime.now().timestamp())}"
        
        view = ModerationButtons(
            user_id=self.user_id,
            username=interaction.user.name,
            original_content=self.data,
            channel_id=interaction.channel.id if interaction.channel else None,
            application_id=new_app_id,
            guild_id=str(interaction.guild.id) if interaction.guild else None
        )
        
        embed = view.create_embed(self.data, self.user_id)
        log_channel = interaction.client.get_channel(config.get_channel_id("log_channel") or 0)
        if log_channel:
            await log_channel.send(embed=embed, view=view)
            await interaction.followup.send("✅ Анкета отправлена на повторную модерацию!", ephemeral=True)
        else:
            await interaction.followup.send("❌ Канал логов не найден!", ephemeral=True)


class ModerationButtons(SafeView):
    """Кнопки модерации анкеты: Одобрить, Отклонить, Редактировать"""
    
    def __init__(self, user_id, username, original_content, channel_id, application_id=None, guild_id=None):
        super().__init__(timeout=86400)
        self.user_id = user_id
        self.username = username
        self.original_content = original_content
        self.channel_id = channel_id
        self.application_id = application_id or f"{user_id}_{int(datetime.now().timestamp())}"
        self.guild_id = guild_id
        self.decision_made = False
    
    def create_embed(self, data, user_id=None):
        embed = nice_embed(
            "📝 Новая заявка на модерацию",
            f"Заявка от <@{user_id or self.user_id}> требует проверки",
            color=C.GOLD
        )
        embed.add_field(name="👤 Пользователь", value=f"<@{user_id or self.user_id}>", inline=True)
        
        content = ""
        for key, value in data.items():
            content += f"**{key}:** {value}\n"
        if content:
            embed.add_field(name="📝 Содержание", value=content[:1000], inline=False)
        
        return embed
    
    @discord.ui.button(label='✅ Одобрить', style=discord.ButtonStyle.success)
    async def approve(self, interaction: discord.Interaction, button: Button):
        if self.decision_made:
            await interaction.response.send_message("❌ Решение уже принято!", ephemeral=True)
            return
        if not (interaction.user.guild_permissions.administrator or getattr(interaction.user.guild_permissions, "moderate_members", False)):
            await interaction.response.send_message("❌ Нет прав!", ephemeral=True)
            return
        
        self.decision_made = True
        from services.application_service import ApplicationService
        app_service = ApplicationService()
        
        app_service.save_application(
            self.application_id,
            self.user_id,
            self.username,
            self.original_content,
            str(interaction.user.id),
            self.guild_id
        )
        
        # Отправляем анкету в канал знакомств
        channel = interaction.client.get_channel(int(self.channel_id)) if self.channel_id else None
        if channel:
            content = self._get_final_content()
            view = ChatButtons(self.application_id, self.user_id, self.guild_id)
            await channel.send(content, view=view)
        
        await interaction.response.send_message("✅ Анкета одобрена!", ephemeral=True)
        self.stop()
    
    @discord.ui.button(label='✏️ Редактировать', style=discord.ButtonStyle.primary)
    async def edit(self, interaction: discord.Interaction, button: Button):
        if self.decision_made:
            await interaction.response.send_message("❌ Решение уже принято!", ephemeral=True)
            return
        if not (interaction.user.guild_permissions.administrator or getattr(interaction.user.guild_permissions, "moderate_members", False)):
            await interaction.response.send_message("❌ Нет прав!", ephemeral=True)
            return
        
        modal = EditApplicationModal(self.original_content, interaction.message, self.user_id, self.application_id)
        await interaction.response.send_modal(modal)
    
    @discord.ui.button(label='❌ Отклонить', style=discord.ButtonStyle.danger)
    async def reject(self, interaction: discord.Interaction, button: Button):
        if self.decision_made:
            await interaction.response.send_message("❌ Решение уже принято!", ephemeral=True)
            return
        if not (interaction.user.guild_permissions.administrator or getattr(interaction.user.guild_permissions, "moderate_members", False)):
            await interaction.response.send_message("❌ Нет прав!", ephemeral=True)
            return
        
        self.decision_made = True
        from services.application_service import ApplicationService
        app_service = ApplicationService()
        app_service.delete_application(self.application_id)
        
        await interaction.response.send_message("❌ Анкета отклонена!", ephemeral=True)
        self.stop()
    
    def _get_final_content(self):
        c = self.original_content
        return (
            f"👤 **Автор заявки:** <@{self.user_id}>\n"
            f"🌙 Имя: {c.get('Имя', 'Не указано')}\n"
            f"🎂 Возраст: {c.get('Возраст', 'Не указан')}\n"
            f"💫 О себе: {c.get('О себе', 'Не указано')}\n"
            f"🌸 Кого ищу: {c.get('Кого ищу', 'Не указано')}\n"
            f"📜 Пожелание: {c.get('Пожелание', 'Не указано')}"
        )


class PermissionRequestView(SafeView):
    """Запрос разрешения на чат владельцу анкеты"""
    
    def __init__(self, application_id: str, requester_id: str, owner_id: str, guild_id: str):
        super().__init__(timeout=3600)
        self.application_id = application_id
        self.requester_id = requester_id
        self.owner_id = owner_id
        self.guild_id = guild_id
    
    @discord.ui.button(label='✅ Разрешить', style=discord.ButtonStyle.success)
    async def permit(self, interaction: discord.Interaction, button: Button):
        if str(interaction.user.id) != str(self.owner_id):
            await interaction.response.send_message("❌ Это сообщение не для вас!", ephemeral=True)
            return
        
        await interaction.response.send_message("✅ Вы разрешили начать чат!", ephemeral=True)
        self.stop()
        
        # Отправляем уведомление инициатору
        try:
            requester = await interaction.client.fetch_user(int(self.requester_id))
            if requester:
                embed = nice_embed("✅ Разрешение получено!", "Владелец анкеты разрешил начать чат.", color=C.GREEN)
                await requester.send(embed=embed)
                # Здесь будет создание чата
        except:
            pass
    
    @discord.ui.button(label='❌ Отказать', style=discord.ButtonStyle.danger)
    async def deny(self, interaction: discord.Interaction, button: Button):
        if str(interaction.user.id) != str(self.owner_id):
            await interaction.response.send_message("❌ Это сообщение не для вас!", ephemeral=True)
            return
        
        await interaction.response.send_message("❌ Вы отказали в начале чата.", ephemeral=True)
        self.stop()
        
        try:
            requester = await interaction.client.fetch_user(int(self.requester_id))
            if requester:
                await requester.send("❌ Владелец анкеты отказал в начале чата.")
        except:
            pass
