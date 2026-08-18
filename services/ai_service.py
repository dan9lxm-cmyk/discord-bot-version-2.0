"""
Сервис для ИИ-собеседника.
"""

import os
import random
import asyncio
from typing import Optional

import aiohttp

from services.base import BaseService
from core.database import db
from utils.logging import log_exc


class AIService(BaseService):
    """ИИ-собеседник"""
    
    def __init__(self):
        super().__init__()
        self.persona = ("Ты — дружелюбный собеседник сервера. "
                        "Общайся тепло, поддерживай разговор, "
                        "задавай вопросы, будь краток (до 3-4 предложений).")
        
        self.fallback = [
            "🌙 Интересно рассказываешь! А что для тебя самое ценное в общении?",
            "🌸 Понимаю тебя. Расскажи ещё что-нибудь о себе!",
            "🍵 Звучит здорово! Как прошёл твой день?",
            "⚔️ Ого, любопытно! И как ты к этому относишься?",
            "🏮 Я слушаю тебя внимательно. Продолжай!",
            "🎋 А если подумать с другой стороны — что бы ты изменил(а)?"
        ]
        
        self.greetings = [
            "{mention}, привет! 👋 Как у тебя дела?",
            "{mention}, привет-привет! 🌸 Как настроение?",
            "{mention}, здравствуй! 🍵 Рад тебя видеть!",
            "{mention}, салют! ⚔️ Что нового?"
        ]
    
    def get_ai_chats(self) -> dict:
        """Получить активные ИИ-сессии"""
        return db.get_ai_chats().get("chats", {})
    
    def save_ai_chats(self, data: dict):
        """Сохранить ИИ-сессии"""
        db.save_ai_chats({"chats": data})
    
    async def get_reply(self, text: str) -> str:
        """Получить ответ от ИИ или fallback"""
        key = os.environ.get("AI_API_KEY")
        base = os.environ.get("AI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        model = os.environ.get("AI_MODEL", "gpt-4o-mini")
        
        if not key:
            await asyncio.sleep(random.uniform(0.5, 1.5))
            return random.choice(self.fallback)
        
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": self.persona},
                {"role": "user", "content": text[:1500]}
            ],
            "max_tokens": 400,
            "temperature": 0.9
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{base}/chat/completions",
                    json=payload,
                    headers={"Authorization": f"Bearer {key}"},
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status == 429:
                        return "🤖 *Закончились токены на API. Администратор уведомлён.*"
                    if response.status in (401, 403):
                        return "🤖 *Проблемы с доступом к нейросети. Перешёл в оффлайн-режим.*"
                    if response.status != 200:
                        raise Exception(f"Status {response.status}")
                    
                    data = await response.json()
                    return data["choices"][0]["message"]["content"]
        except Exception as e:
            log_exc("Ошибка ИИ-API", e)
            return random.choice(self.fallback)
    
    def get_greeting(self, mention: str) -> str:
        """Случайное приветствие"""
        return random.choice(self.greetings).format(mention=mention)