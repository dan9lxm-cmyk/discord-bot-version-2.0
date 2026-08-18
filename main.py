"""

Точка входа бота.

Запускает бота с настройками из .env.

"""



import os

import sys

import asyncio

import logging

from datetime import datetime



import discord

from discord.ext import commands



# =====================================================================

# ИМПОРТЫ

# =====================================================================



from config.settings import DISCORD_TOKEN, COMMAND_PREFIX, ENV

from core.bot import bot

from core.constants import C

from core.database import db

from utils.logging import setup_exception_handler, log_exc, send_error_log

from utils.safe import safe_get_channel



# =====================================================================

# НАСТРОЙКА ЛОГГИРОВАНИЯ

# =====================================================================



logging.basicConfig(

    level=logging.INFO,

    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'

)

logger = logging.getLogger(__name__)



# Глобальный обработчик ошибок

setup_exception_handler()



# =====================================================================

# СОБЫТИЕ on_ready

# =====================================================================



@bot.event

async def on_ready():

    """Запуск бота"""

    print(f"\n{'='*50}")

    print(f"✅ Бот запущен как {bot.user}")

    print(f"📊 Серверов: {len(bot.guilds)}")

    print(f"⚙️  Префикс: {COMMAND_PREFIX}")

    print(f"🌍 Окружение: {ENV}")

    print(f"{'='*50}\n")

    

    # Устанавливаем статус

    await bot.change_presence(

        status=discord.Status.online,

        activity=discord.Activity(

            type=discord.ActivityType.playing,

            name=f"{COMMAND_PREFIX}help • Тяньмэнь"

        )

    )

    


    # ИНИЦИАЛИЗАЦИЯ СЕРВЕРОВ

    for guild in bot.guilds:
        try:
            print(f"🔄 Инициализация сервера: {guild.name}")

            # Создаём канал ошибок если нет
            from utils.logging import ensure_error_channel
            await ensure_error_channel(guild)

            # from config.manager import config
            # for key in config.get_all_channels():
            #     if not key.startswith("category_"):
            #         await safe_get_channel(guild, key, create_if_missing=True)

            print(f"✅ Сервер {guild.name} инициализирован")
        except Exception as e:
            log_exc(f"❌ Ошибка инициализации сервера {guild.name}", e)


    # ЗАГРУЗКА КОГОВ

    async def load_cogs():
        cogs_list = ['cogs.help', 'cogs.ping', 'cogs.dating']
        for cog in cogs_list:
            try:
                await bot.load_extension(cog)
                print(f"✅ Загружен ког: {cog}")
            except Exception as e:
                print(f"❌ Ошибка загрузки {cog}: {e}")

    await load_cogs()

    print("✅ Бот готов к работе!")





# =====================================================================

# СОБЫТИЕ on_member_join

# =====================================================================



@bot.event

async def on_member_join(member: discord.Member):

    """Новый участник на сервере"""

    if member.bot:

        return

    

    try:

        # Выдаём роль новичка

        from services.role_service import RoleService

        role_service = RoleService()

        await role_service.assign_newbie_role(member)

        

        # Анти-альт проверка

        from services.alt_service import AltService

        alt_service = AltService()

        await alt_service.on_member_join(member)

        

        print(f"👋 Новый участник: {member.name} ({member.id})")

    except Exception as e:

        log_exc("Ошибка on_member_join", e)





# =====================================================================

# СОБЫТИЕ on_member_remove

# =====================================================================



@bot.event

async def on_member_remove(member: discord.Member):

    """Участник покинул сервер"""

    if member.bot:

        return

    print(f"👋 Участник покинул: {member.name} ({member.id})")





# =====================================================================

# СОБЫТИЕ on_message

# =====================================================================



@bot.event

async def on_message(message: discord.Message):

    """Обработка сообщений"""

    if message.author.bot:

        await bot.process_commands(message)

        return

    

    if not isinstance(message.channel, discord.TextChannel):

        await bot.process_commands(message)

        return

    

    try:

        # Обработка ИИ-чатов

        from services.ai_service import AIService

        ai_service = AIService()

        ai_chats = ai_service.get_ai_chats()

        

        if str(message.channel.id) in ai_chats:

            async with message.channel.typing():

                reply = await ai_service.get_reply(message.content)

                await message.reply(reply[:1900])

            return

        

        # Обработка команд

        await bot.process_commands(message)

    except Exception as e:

        log_exc("Ошибка on_message", e)

        await bot.process_commands(message)





# =====================================================================

# ОБРАБОТКА ОШИБОК КОМАНД

# =====================================================================



@bot.event

async def on_command_error(ctx: commands.Context, error):

    """Глобальный обработчик ошибок команд"""

    if isinstance(error, commands.CommandNotFound):

        return

    

    if isinstance(error, commands.MissingPermissions):

        await ctx.send("❌ У вас недостаточно прав для этой команды.")

        return

    

    if isinstance(error, commands.BadArgument):

        await ctx.send(f"❌ Неправильный аргумент: {error}")

        return

    

    if isinstance(error, commands.MissingRequiredArgument):

        await ctx.send(f"❌ Не хватает аргумента: {error.param.name}")

        return

    

    # Остальные ошибки

    log_exc(f"Ошибка команды {ctx.command}", error)

    await ctx.send("❌ Произошла ошибка. Администрация уведомлена.")





# =====================================================================

# ЗАПУСК

# =====================================================================





# =====================================================================

# ТЕСТОВАЯ КОМАНДА

# =====================================================================






if __name__ == "__main__":

    if not DISCORD_TOKEN:

        print("❌ DISCORD_TOKEN не найден в .env!")

        sys.exit(1)

    

    try:

        print(f"🚀 Запуск бота... (префикс: {COMMAND_PREFIX})")

        bot.run(DISCORD_TOKEN)

    except KeyboardInterrupt:

        print("\n🛑 Бот остановлен пользователем.")

    except Exception as e:

        print(f"❌ Критическая ошибка: {e}")

        sys.exit(1)