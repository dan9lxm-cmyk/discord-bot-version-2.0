"""
Интерактивная справка с разделами:
- Все команды
- Только для наставников
- Только для администраторов
"""

import discord
from discord.ext import commands
from discord.ui import Button, View

from core.constants import C, DIV
from utils.embed_builder import nice_embed
from utils.permissions import is_staff, is_mentor
from config.manager import config


class HelpView(View):
    """Главное меню справки"""
    
    def __init__(self, user: discord.Member):
        super().__init__(timeout=120)
        self.user = user
        
        # Кнопки для переключения разделов
        self.add_item(Button(label="👥 Все", style=discord.ButtonStyle.primary, custom_id="help_all"))
        self.add_item(Button(label="📜 Наставники", style=discord.ButtonStyle.secondary, custom_id="help_mentor", disabled=not is_mentor(user)))
        self.add_item(Button(label="🛡 Администраторы", style=discord.ButtonStyle.danger, custom_id="help_admin", disabled=not is_staff(user)))
        
        self.add_item(Button(label="❌ Закрыть", style=discord.ButtonStyle.secondary, custom_id="help_close"))
    
    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.user.id:
            await interaction.response.send_message("❌ Это меню не для вас!", ephemeral=True)
            return False
        return True
    
    @discord.ui.button(label="👥 Все", style=discord.ButtonStyle.primary, custom_id="help_all")
    async def show_all(self, interaction: discord.Interaction, button: Button):
        embed = self._build_all_embed()
        await interaction.response.edit_message(embed=embed, view=self)
    
    @discord.ui.button(label="📜 Наставники", style=discord.ButtonStyle.secondary, custom_id="help_mentor")
    async def show_mentor(self, interaction: discord.Interaction, button: Button):
        if not is_mentor(self.user):
            await interaction.response.send_message("❌ Этот раздел только для наставников!", ephemeral=True)
            return
        embed = self._build_mentor_embed()
        await interaction.response.edit_message(embed=embed, view=self)
    
    @discord.ui.button(label="🛡 Администраторы", style=discord.ButtonStyle.danger, custom_id="help_admin")
    async def show_admin(self, interaction: discord.Interaction, button: Button):
        if not is_staff(self.user):
            await interaction.response.send_message("❌ Этот раздел только для администраторов!", ephemeral=True)
            return
        embed = self._build_admin_embed()
        await interaction.response.edit_message(embed=embed, view=self)
    
    @discord.ui.button(label="❌ Закрыть", style=discord.ButtonStyle.secondary, custom_id="help_close")
    async def close_help(self, interaction: discord.Interaction, button: Button):
        await interaction.response.edit_message(content="✅ Справка закрыта.", embed=None, view=None)
    
    def _build_all_embed(self) -> discord.Embed:
        """Все команды"""
        embed = nice_embed(
            "📖 Справка по командам",
            f"Префикс: `$`\n{DIV}",
            color=C.BLUE
        )
        
        embed.add_field(
            name="📖 Общие",
            value=(
                "`$help` - Показать справку\n"
                "`$ping` - Проверка работы бота\n"
                "`$find [текст]` - Поиск анкет\n"
                "`$stats` - Статистика бота\n"
                "`$update_roles` - Смена ролей"
            ),
            inline=False
        )
        
        embed.add_field(
            name="💌 Анкеты и знакомства",
            value=(
                "`$list_chats` - Мои активные диалоги\n"
                "`$create_chat @` - Начать чат\n"
                "`$clear_chat [ID]` - Завершить диалог\n"
                "`$block @` - Заблокировать\n"
                "`$unblock @` - Разблокировать\n"
                "`$blocked` - Список заблокированных"
            ),
            inline=False
        )
        
        embed.add_field(
            name="💀 Цитатник",
            value=(
                "`$quote_now` - Случайная цитата\n"
                "`$quote_start [сек]` - 🔒 Автоцитатник\n"
                "`$quote_stop` - 🔒 Остановить\n"
                "`$quote_status` - Статус"
            ),
            inline=False
        )
        
        embed.add_field(
            name="🤖 ИИ-собеседник",
            value=(
                "`$ai_start` - Создать ИИ-чат\n"
                "`$ai_stop` - Завершить ИИ-чат"
            ),
            inline=False
        )
        
        embed.add_field(
            name="🎁 Розыгрыши и опросы",
            value=(
                "`$giveaway` - 🔒 Создать розыгрыш\n"
                "`$опрос` - 🔒 Создать опрос\n"
                "`$опрос-голосование` - 🔒 Опрос + голосование"
            ),
            inline=False
        )
        
        embed.set_footer(text="🔒 — команды с ограниченным доступом")
        return embed
    
    def _build_mentor_embed(self) -> discord.Embed:
        """Команды для наставников"""
        embed = nice_embed(
            "📜 Команды для наставников",
            f"{DIV}",
            color=C.GOLD
        )
        
        embed.add_field(
            name="📜 Наставничество",
            value=(
                "`$mentor_panel` - Панель заявок на наставников\n"
                "`$alt_check @` - Проверка на альт-аккаунт"
            ),
            inline=False
        )
        
        return embed
    
    def _build_admin_embed(self) -> discord.Embed:
        """Команды для администраторов"""
        embed = nice_embed(
            "🛡 Команды администратора",
            f"{DIV}",
            color=C.RED
        )
        
        embed.add_field(
            name="🏗️ Управление сервером",
            value=(
                "`$admin` - Главное меню управления\n"
                "`$structure apply [шаблон]` - Применить структуру\n"
                "`$channel set [тип] #канал` - Назначить канал\n"
                "`$role set [тип] @роль` - Назначить роль\n"
                "`$welcome edit` - Редактировать приветствие\n"
                "`$config show` - Показать настройки"
            ),
            inline=False
        )
        
        embed.add_field(
            name="🛠️ Модерация",
            value=(
                "`$clean_apps` - Удалить неактивные анкеты\n"
                "`$fix_buttons` - Восстановить кнопки\n"
                "`$moderate` - Проверить канал анкет\n"
                "`$set_inactive [часы|off]` - Автозакрытие чатов\n"
                "`$set_cooldown on/off` - Кулдаун анкет\n"
                "`$self_test` - Автотест бота"
            ),
            inline=False
        )
        
        embed.add_field(
            name="🎮 Игры",
            value=(
                "`$games` - Панель управления играми\n"
                "`$games add <имя> | [эмодзи]` - Добавить игру\n"
                "`$games remove <имя>` - Удалить игру\n"
                "`$games rename <старое> | <новое>` - Переименовать"
            ),
            inline=False
        )
        
        return embed


class HelpCog(commands.Cog):
    """Справка"""
    
    def __init__(self, bot):
        self.bot = bot
    
    @commands.hybrid_command(name='help')
    async def help_cmd(self, ctx: commands.Context):
        """Показать справку по командам"""
        embed = self._build_all_embed()
        view = HelpView(ctx.author)
        await ctx.send(embed=embed, view=view)
        try:
            await ctx.message.delete()
        except:
            pass


async def setup(bot):
    await bot.add_cog(HelpCog(bot))
