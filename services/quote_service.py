"""
Сервис для работы с цитатником.
"""

import random
import re
from datetime import datetime
from typing import List, Optional, Tuple

import aiohttp
from bs4 import BeautifulSoup

from services.base import BaseService
from core.database import db
from utils.logging import log_exc


class QuoteParser:
    """Парсинг цитат с сайта"""
    
    def __init__(self):
        self.quotes: List[str] = []
        self.last_update: Optional[datetime] = None
        self.is_loading: bool = False
    
    def get_fallback_quotes(self) -> List[str]:
        """Запасные цитаты, если сайт недоступен"""
        return [
            "Буря мглою небо кроет. I'm sexy and i know it",
            "Если тебе тяжело что-то нести - представь, что ты это спиздил",
            "Последний смеется тот, кто хуже всех соображает",
            "Утром йога - вечером дорога",
            "Когда человек тонет - ему не нужны уроки плавания",
            "Побеждает победитель. Проигрывает - проигрыватель",
            "Методом проб и ошибок - я пробовал и ошибался",
            "Делу время, а мне похуй сейчас",
            "Если обидели - не обижайся, Если ударили - не ударяйся",
            "Береги честь с молода, а яйца от холода",
            "Зачем идти на похороны друга, если он на твои не придёт?",
            "Если пьянка неизбежна, пей первым"
        ]
    
    async def fetch_quotes(self) -> List[str]:
        """Загрузить цитаты с сайта"""
        if self.is_loading:
            return self.quotes
        
        self.is_loading = True
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get('https://stathamcitaty.ru', timeout=aiohttp.ClientTimeout(total=10)) as response:
                    if response.status != 200:
                        return self.quotes or self.get_fallback_quotes()
                    
                    html = await response.text()
                    soup = BeautifulSoup(html, 'html.parser')
                    quotes = []
                    content = soup.get_text()
                    
                    # Поиск цитат в формате «текст» (с) Джейсон Стетхем
                    matches = re.findall(r'«([^»]+)»\s*\(с\)\s*Джейсон\s*Стетхем', content)
                    if matches:
                        for match in matches:
                            clean = match.strip()
                            if clean and len(clean) > 5:
                                quotes.append(clean)
                    
                    # Если не нашлись — ищем другие паттерны
                    if not quotes:
                        for pattern in [r'«([^»]+)»', r'"([^"]+)"']:
                            for match in re.findall(pattern, content):
                                clean = match.strip()
                                if clean and 5 < len(clean) < 500:
                                    idx = content.find(clean)
                                    surrounding = content[max(0, idx-50):idx+len(clean)+50]
                                    if 'Стетхем' in surrounding or 'с) ' in surrounding:
                                        quotes.append(clean)
                    
                    if not quotes:
                        quotes = self.get_fallback_quotes()
                    
                    self.quotes = list(dict.fromkeys(quotes))
                    self.last_update = datetime.now()
                    print(f"✅ Загружено {len(self.quotes)} цитат")
                    return self.quotes
        except Exception as e:
            log_exc("Ошибка парсинга цитат", e)
            if not self.quotes:
                self.quotes = self.get_fallback_quotes()
            return self.quotes
        finally:
            self.is_loading = False
    
    def get_random_quote(self) -> str:
        """Случайная цитата"""
        if not self.quotes:
            self.quotes = self.get_fallback_quotes()
        return random.choice(self.quotes)


class QuoteManager:
    """Управление цитатником (автопостинг)"""
    
    def __init__(self):
        self.is_running: bool = False
        self.interval: int = 3600
        self.channel_id: Optional[int] = None
        self.quote_count: int = 0
        self.used_quotes: List[str] = []
        self.parser = QuoteParser()
    
    def start(self, channel_id: int, interval: int = 3600) -> Tuple[bool, str]:
        """Запустить цитатник"""
        if self.is_running:
            return False, "Цитатник уже запущен!"
        
        self.is_running = True
        self.channel_id = channel_id
        self.interval = max(10, min(86400, interval))
        self.used_quotes = []
        self.quote_count = 0
        
        # Сохраняем в настройки
        self._persist()
        return True, f"✅ Цитатник запущен! Интервал: {self.interval} сек"
    
    def stop(self) -> Tuple[bool, str]:
        """Остановить цитатник"""
        if not self.is_running:
            return False, "Цитатник уже остановлен!"
        
        self.is_running = False
        self.channel_id = None
        self._persist()
        return True, f"✅ Цитатник остановлен! Отправлено цитат: {self.quote_count}"
    
    def _persist(self):
        """Сохранить состояние"""
        settings = db.get_bot_settings()
        settings["quote"] = {
            "is_running": self.is_running,
            "channel_id": self.channel_id,
            "interval": self.interval,
            "quote_count": self.quote_count
        }
        db.save_bot_settings(settings)
    
    def load_state(self):
        """Загрузить состояние"""
        settings = db.get_bot_settings()
        quote_data = settings.get("quote", {})
        self.is_running = quote_data.get("is_running", False)
        self.channel_id = quote_data.get("channel_id")
        self.interval = quote_data.get("interval", 3600)
        self.quote_count = quote_data.get("quote_count", 0)
    
    def get_random_quote(self) -> str:
        """Получить цитату (с отслеживанием использованных)"""
        available = [q for q in self.parser.quotes if q not in self.used_quotes]
        if not available:
            self.used_quotes = []
            available = self.parser.quotes.copy()
        
        if not available:
            return "Цитаты не загружены."
        
        quote = random.choice(available)
        self.used_quotes.append(quote)
        self.quote_count += 1
        return quote
    
    def get_status(self) -> dict:
        """Статус цитатника"""
        return {
            "is_running": self.is_running,
            "interval": self.interval,
            "channel_id": self.channel_id,
            "quote_count": self.quote_count,
            "quotes_loaded": len(self.parser.quotes)
        }


# Единый экземпляр
quote_manager = QuoteManager()
