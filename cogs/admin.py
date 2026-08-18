"""
Административные команды.
Все настройки сохраняются в server_config.json.
"""

import discord
from discord.ext import commands
from discord.ui import Button, View, Select

from core.constants import C, DIV
from utils.embed_builder import nice_embed
from utils.permissions import admin_only
from utils.safe import safe_get_channel, safe_get_role, safe_rename_channel, safe_rename_role
from services.structure_service import StructureService


class AdminCog(commands.Cog):
    """Администрирование сервера"""

    def __init__(self, bot):
        self.bot = bot
        self.config = bot.config
        self.structure_service = StructureService()

    # =====================================================================
    # КОМАНДЫ УПРАВЛЕНИЯ РОЛЯМИ
    # =====================================================================

    @commands.hybrid_command(name='role_create')
    @admin_only
    async def role_create(self, ctx: commands.Context, name: str, color: str = "#95A5A6"):
        """Создать новую роль. Пример: $role_create "Новая роль" #FF5733"""
        try:
            color_hex = color.lstrip("#")
            color_obj = discord.Color(int(color_hex, 16))
            role = await ctx.guild.create_role(name=name, color=color_obj, mentionable=True)
            await ctx.send(f"✅ Роль **{role.name}** создана! ID: {role.id}")
        except Exception as e:
            await ctx.send(f"❌ Ошибка: {e}")

    @commands.hybrid_command(name='role_delete')
    @admin_only
    async def role_delete(self, ctx: commands.Context, role: discord.Role):
        """Удалить роль. Пример: $role_delete @роль"""
        try:
            await role.delete()
            await ctx.send(f"✅ Роль **{role.name}** удалена!")
        except Exception as e:
            await ctx.send(f"❌ Ошибка: {e}")

    @commands.hybrid_command(name='role_color')
    @admin_only
    async def role_color(self, ctx: commands.Context, role: discord.Role, color: str):
        """Сменить цвет роли. Пример: $role_color @роль #FF5733"""
        try:
            color_hex = color.lstrip("#")
            color_obj = discord.Color(int(color_hex, 16))
            await role.edit(color=color_obj)
            await ctx.send(f"✅ Цвет роли **{role.name}** изменён на `{color}`")
        except Exception as e:
            await ctx.send(f"❌ Ошибка: {e}")

    @commands.hybrid_command(name='role_rename')
    @admin_only
    async def role_rename(self, ctx: commands.Context, role: discord.Role, new_name: str):
        """Переименовать роль. Пример: $role_rename @роль "Новое имя" """
        try:
            await role.edit(name=new_name)
            await ctx.send(f"✅ Роль **{role.name}** переименована в **{new_name}**")
        except Exception as e:
            await ctx.send(f"❌ Ошибка: {e}")

    # =====================================================================
    # КОМАНДЫ УПРАВЛЕНИЯ КАНАЛАМИ
    # =====================================================================

    @commands.hybrid_command(name='channel_create')
    @admin_only
    async def channel_create(self, ctx: commands.Context, name: str, category: discord.CategoryChannel = None):
        """Создать канал. Пример: $channel_create "новый-канал" #категория"""
        try:
            channel = await ctx.guild.create_text_channel(name, category=category)
            await ctx.send(f"✅ Канал **{channel.name}** создан! {channel.mention}")
        except Exception as e:
            await ctx.send(f"❌ Ошибка: {e}")

    @commands.hybrid_command(name='channel_delete')
    @admin_only
    async def channel_delete(self, ctx: commands.Context, channel: discord.TextChannel):
        """Удалить канал. Пример: $channel_delete #канал"""
        try:
            await channel.delete()
            await ctx.send(f"✅ Канал **{channel.name}** удалён!")
        except Exception as e:
            await ctx.send(f"❌ Ошибка: {e}")

    @commands.hybrid_command(name='channel_rename')
    @admin_only
    async def channel_rename(self, ctx: commands.Context, channel: discord.TextChannel, new_name: str):
        """Переименовать канал. Пример: $channel_rename #канал "новое-имя" """
        try:
            await channel.edit(name=new_name)
            await ctx.send(f"✅ Канал **{channel.name}** переименован в **{new_name}**")
        except Exception as e:
            await ctx.send(f"❌ Ошибка: {e}")

    @commands.hybrid_command(name='channel_move')
    @admin_only
    async def channel_move(self, ctx: commands.Context, channel: discord.TextChannel, category: discord.CategoryChannel):
        """Переместить канал. Пример: $channel_move #канал "Новая категория" """
        try:
            await channel.edit(category=category)
            await ctx.send(f"✅ Канал **{channel.name}** перемещён в **{category.name}**")
        except Exception as e:
            await ctx.send(f"❌ Ошибка: {e}")

    # =====================================================================
    # КОМАНДЫ УПРАВЛЕНИЯ СТРУКТУРОЙ
    # =====================================================================

    @commands.hybrid_command(name='structure_apply')
    @admin_only
    async def structure_apply(self, ctx: commands.Context, template: str = "neutral"):
        """
        Применить шаблон структуры.
        Доступно: neutral, gaming, minimal
        Пример: $structure_apply gaming
        """
        result = await self.structure_service.apply_template(ctx.guild, template)

        embed = nice_embed(
            "🏗️ Применение структуры",
            f"Шаблон: **{template}**",
            color=C.GREEN if not result.get("errors") else C.RED
        )

        if result.get("renamed"):
            embed.add_field(name="✅ Переименовано", value="\n".join(result["renamed"][:10]), inline=False)
        if result.get("created"):
            embed.add_field(name="🆕 Создано", value="\n".join(result["created"][:10]), inline=False)
        if result.get("errors"):
            embed.add_field(name="❌ Ошибки", value="\n".join(result["errors"][:10]), inline=False)

        await ctx.send(embed=embed)

    @commands.hybrid_command(name='structure_save')
    @admin_only
    async def structure_save(self, ctx: commands.Context, name: str):
        """Сохранить текущую структуру как шаблон. Пример: $structure_save "мой_шаблон" """
        # Сохраняем текущую структуру в server_config.json
        channels = {}
        for channel in ctx.guild.channels:
            if isinstance(channel, (discord.TextChannel, discord.VoiceChannel, discord.CategoryChannel)):
                channels[channel.id] = {
                    "name": channel.name,
                    "type": str(channel.type),
                    "category": channel.category.id if channel.category else None
                }

        self.config.set_setting(f"custom_structure_{name}", channels)
        await ctx.send(f"✅ Структура сохранена как **{name}**")

    # =====================================================================
    # КОМАНДЫ НАСТРОЙКИ ПРИВЕТСТВИЯ
    # =====================================================================

    @commands.hybrid_command(name='welcome_set')
    @admin_only
    async def welcome_set(self, ctx: commands.Context, channel: discord.TextChannel):
        """Установить канал для приветствий. Пример: $welcome_set #канал"""
        self.config.set_setting("welcome_channel", channel.id)
        await ctx.send(f"✅ Канал приветствий: {channel.mention}")

    @commands.hybrid_command(name='welcome_message')
    @admin_only
    async def welcome_message(self, ctx: commands.Context, *, message: str):
        """Установить текст приветствия. Пример: $welcome_message "Добро пожаловать!" """
        self.config.set_setting("welcome_message", message)
        await ctx.send("✅ Текст приветствия обновлён!")

    @commands.hybrid_command(name='welcome_preview')
    @admin_only
    async def welcome_preview(self, ctx: commands.Context):
        """Показать превью приветствия"""
        message = self.config.get_setting("welcome_message", "Добро пожаловать на сервер, {mention}!")
        embed = nice_embed(
            "📜 Превью приветствия",
            message.format(mention=ctx.author.mention, name=ctx.author.display_name, guild=ctx.guild.name),
            color=C.GOLD
        )
        await ctx.send(embed=embed)

    # =====================================================================
    # КОМАНДЫ АНТИ-АЛЬТ
    # =====================================================================

    @commands.hybrid_command(name='alt_threshold')
    @admin_only
    async def alt_threshold(self, ctx: commands.Context, value: int):
        """Установить порог срабатывания анти-альт (0-100). Пример: $alt_threshold 70"""
        if 0 <= value <= 100:
            self.config.set_setting("alt_threshold", value)
            await ctx.send(f"✅ Порог анти-альт установлен: **{value}**")
        else:
            await ctx.send("❌ Значение должно быть от 0 до 100!")

    @commands.hybrid_command(name='alt_quarantine')
    @admin_only
    async def alt_quarantine(self, ctx: commands.Context, mode: str):
        """Включить/выключить карантин. Пример: $alt_quarantine on"""
        if mode.lower() in ["on", "off"]:
            self.config.set_setting("alt_quarantine", mode.lower() == "on")
            await ctx.send(f"✅ Карантин: **{mode.upper()}**")
        else:
            await ctx.send("❌ Используйте `on` или `off`")

    # =====================================================================
    # КОМАНДЫ НАСТРОЙКИ ЛОГИРОВАНИЯ
    # =====================================================================

    @commands.hybrid_command(name='log_set')
    @admin_only
    async def log_set(self, ctx: commands.Context, channel: discord.TextChannel):
        """Установить канал для логов. Пример: $log_set #логи"""
        self.config.set_setting("log_channel", channel.id)
        await ctx.send(f"✅ Канал логов: {channel.mention}")

    @commands.hybrid_command(name='log_level')
    @admin_only
    async def log_level(self, ctx: commands.Context, level: str):
        """Уровень логов: info, debug, error. Пример: $log_level info"""
        if level.lower() in ["info", "debug", "error"]:
            self.config.set_setting("log_level", level.lower())
            await ctx.send(f"✅ Уровень логов: **{level.upper()}**")
        else:
            await ctx.send("❌ Доступно: info, debug, error")

    # =====================================================================
    # КОМАНДЫ ДЛЯ ИГР
    # =====================================================================

    @commands.hybrid_command(name='games_add')
    @admin_only
    async def games_add(self, ctx: commands.Context, name: str, emoji: str = "🎮"):
        """Добавить игру в список. Пример: $games_add CS2 🔫"""
        games = self.config.get_setting("games_list", [])
        if any(g["name"] == name for g in games):
            await ctx.send(f"❌ Игра **{name}** уже есть в списке!")
            return

        games.append({"name": name, "emoji": emoji})
        self.config.set_setting("games_list", games)
        await ctx.send(f"✅ Игра **{name}** добавлена!")

    @commands.hybrid_command(name='games_remove')
    @admin_only
    async def games_remove(self, ctx: commands.Context, name: str):
        """Удалить игру из списка. Пример: $games_remove CS2"""
        games = self.config.get_setting("games_list", [])
        filtered = [g for g in games if g["name"] != name]

        if len(filtered) == len(games):
            await ctx.send(f"❌ Игра **{name}** не найдена!")
            return

        self.config.set_setting("games_list", filtered)
        await ctx.send(f"✅ Игра **{name}** удалена!")

    # =====================================================================
    # ГЛАВНОЕ АДМИН-МЕНЮ
    # =====================================================================

    @commands.hybrid_command(name='admin')
    @admin_only
    async def admin_menu(self, ctx: commands.Context):
        """Открыть админ-панель"""
        embed = nice_embed(
            "🛠 Администрирование сервера",
            f"{DIV}\nВыберите раздел для управления:",
            color=C.BLUE
        )

        view = AdminMenuView(ctx.author.id)
        await ctx.send(embed=embed, view=view)


# =====================================================================
# АДМИН-МЕНЮ (КНОПКИ)
# =====================================================================

class AdminMenuView(View):
    """Главное меню администрирования"""

    def __init__(self, user_id: int):
        super().__init__(timeout=120)
        self.user_id = user_id

        self.add_item(Button(label="📁 Структура", style=discord.ButtonStyle.primary, custom_id="admin_structure"))
        self.add_item(Button(label="🎭 Роли", style=discord.ButtonStyle.primary, custom_id="admin_roles"))
        self.add_item(Button(label="📌 Каналы", style=discord.ButtonStyle.primary, custom_id="admin_channels"))
        self.add_item(Button(label="📜 Приветствие", style=discord.ButtonStyle.primary, custom_id="admin_welcome"))
        self.add_item(Button(label="🛡 Анти-альт", style=discord.ButtonStyle.primary, custom_id="admin_alt"))
        self.add_item(Button(label="⚙️ Настройки", style=discord.ButtonStyle.primary, custom_id="admin_settings"))
        self.add_item(Button(label="🎮 Игры", style=discord.ButtonStyle.primary, custom_id="admin_games"))
        self.add_item(Button(label="📊 Статистика", style=discord.ButtonStyle.primary, custom_id="admin_stats"))
        self.add_item(Button(label="❌ Закрыть", style=discord.ButtonStyle.danger, custom_id="admin_close"))

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ Это меню не для вас!", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="📁 Структура", style=discord.ButtonStyle.primary, custom_id="admin_structure")
    async def structure_btn(self, interaction: discord.Interaction, button: Button):
        embed = nice_embed(
            "🏗️ Управление структурой",
            f"{DIV}\n"
            "`$structure_apply нейтральная` — применить шаблон\n"
            "`$structure_apply игровая` — игровой шаблон\n"
            "`$structure_apply минимальная` — минималистичный шаблон\n"
            "`$structure_save \"название\"` — сохранить текущую структуру",
            color=C.PURPLE
        )
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="🎭 Роли", style=discord.ButtonStyle.primary, custom_id="admin_roles")
    async def roles_btn(self, interaction: discord.Interaction, button: Button):
        embed = nice_embed(
            "🎭 Управление ролями",
            f"{DIV}\n"
            "`$role_create \"Название\" #цвет` — создать роль\n"
            "`$role_delete @роль` — удалить роль\n"
            "`$role_color @роль #цвет` — сменить цвет\n"
            "`$role_rename @роль \"Новое имя\"` — переименовать",
            color=C.PURPLE
        )
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="📌 Каналы", style=discord.ButtonStyle.primary, custom_id="admin_channels")
    async def channels_btn(self, interaction: discord.Interaction, button: Button):
        embed = nice_embed(
            "📌 Управление каналами",
            f"{DIV}\n"
            "`$channel_create \"Название\" #категория` — создать канал\n"
            "`$channel_delete #канал` — удалить канал\n"
            "`$channel_rename #канал \"Новое имя\"` — переименовать\n"
            "`$channel_move #канал \"Категория\"` — переместить",
            color=C.PURPLE
        )
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="📜 Приветствие", style=discord.ButtonStyle.primary, custom_id="admin_welcome")
    async def welcome_btn(self, interaction: discord.Interaction, button: Button):
        embed = nice_embed(
            "📜 Настройка приветствия",
            f"{DIV}\n"
            "`$welcome_set #канал` — установить канал\n"
            "`$welcome_message \"Текст\"` — установить текст\n"
            "`$welcome_preview` — показать превью",
            color=C.PURPLE
        )
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="🛡 Анти-альт", style=discord.ButtonStyle.primary, custom_id="admin_alt")
    async def alt_btn(self, interaction: discord.Interaction, button: Button):
        embed = nice_embed(
            "🛡 Настройка анти-альт",
            f"{DIV}\n"
            "`$alt_threshold 70` — порог срабатывания\n"
            "`$alt_quarantine on/off` — включить карантин",
            color=C.PURPLE
        )
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="⚙️ Настройки", style=discord.ButtonStyle.primary, custom_id="admin_settings")
    async def settings_btn(self, interaction: discord.Interaction, button: Button):
        embed = nice_embed(
            "⚙️ Общие настройки",
            f"{DIV}\n"
            "`$log_set #канал` — канал логов\n"
            "`$log_level info` — уровень логов",
            color=C.PURPLE
        )
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="🎮 Игры", style=discord.ButtonStyle.primary, custom_id="admin_games")
    async def games_btn(self, interaction: discord.Interaction, button: Button):
        embed = nice_embed(
            "🎮 Управление играми",
            f"{DIV}\n"
            "`$games_add \"Название\" 🎮` — добавить игру\n"
            "`$games_remove \"Название\"` — удалить игру",
            color=C.PURPLE
        )
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="📊 Статистика", style=discord.ButtonStyle.primary, custom_id="admin_stats")
    async def stats_btn(self, interaction: discord.Interaction, button: Button):
        # Собираем статистику
        guild = interaction.guild
        embed = nice_embed(
            "📊 Статистика сервера",
            f"**Участников:** {guild.member_count}\n"
            f"**Каналов:** {len(guild.channels)}\n"
            f"**Ролей:** {len(guild.roles)}",
            color=C.GREEN
        )
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="❌ Закрыть", style=discord.ButtonStyle.danger, custom_id="admin_close")
    async def close_btn(self, interaction: discord.Interaction, button: Button):
        await interaction.response.edit_message(content="✅ Панель закрыта.", embed=None, view=None)


async def setup(bot):
    await bot.add_cog(AdminCog(bot))
