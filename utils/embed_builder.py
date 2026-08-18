"""
Создание эмбедов и отправка сообщений.
"""

import discord
from datetime import datetime

from core.constants import C, DIV, FOOTER_TEXT, NO_PING


def nice_embed(
    title: str,
    description: str = "",
    color: discord.Color = None,
    footer: str = FOOTER_TEXT
) -> discord.Embed:
    """
    Создаёт красивый эмбед с единым стилем.
    """
    embed = discord.Embed(
        title=title,
        description=description,
        color=color or C.PINK
    )
    if footer:
        embed.set_footer(text=footer)
    embed.timestamp = datetime.now()
    return embed


async def send_mention_embed(
    channel: discord.TextChannel,
    embed: discord.Embed,
    users: list = None,
    roles: list = None,
    view: discord.ui.View = None
) -> discord.Message:
    """
    Отправляет эмбед с кликабельными упоминаниями БЕЗ пинга.
    """
    try:
        parts = []
        seen = set()
        
        # Пользователи
        for obj in (users or []):
            if obj is None:
                continue
            obj_id = getattr(obj, "id", obj)
            if str(obj_id) in seen:
                continue
            seen.add(str(obj_id))
            if isinstance(obj, (discord.User, discord.Member)):
                parts.append(obj.mention)
            else:
                parts.append(f"<@{obj_id}>")
        
        # Роли
        for obj in (roles or []):
            if obj is None:
                continue
            obj_id = getattr(obj, "id", obj)
            if str(obj_id) in seen:
                continue
            seen.add(str(obj_id))
            if isinstance(obj, discord.Role):
                parts.append(obj.mention)
            else:
                parts.append(f"<@&{obj_id}>")
        
        content = " • ".join(parts) or None
        return await channel.send(
            content=content,
            embed=embed,
            view=view,
            allowed_mentions=NO_PING
        )
    except Exception as e:
        print(f"❌ Ошибка send_mention_embed: {e}")
        try:
            return await channel.send(embed=embed, view=view)
        except Exception:
            return None
