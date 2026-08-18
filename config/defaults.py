"""
Дефолтные значения для server_config.json
Используются при первом запуске бота
"""

# =====================================================================
# ДЕФОЛТНЫЕ КАНАЛЫ (нейтральная структура)
# =====================================================================
DEFAULT_CHANNELS = {
    # Входная зона
    "welcome": {"name": "📌｜правила", "type": "text"},
    "role_change": {"name": "🎭｜выбор-ролей", "type": "text"},
    "greeting": {"name": "👋｜приветственный", "type": "text"},
    
    # Общение
    "general": {"name": "💬｜общий-чат", "type": "text"},
    "bots": {"name": "🎲｜боты-и-развлечения", "type": "text"},
    "media": {"name": "📸｜фото-и-мемы", "type": "text"},
    "music": {"name": "🎵｜музыкальный-салон", "type": "text"},
    
    # Игры
    "lfg": {"name": "📢｜поиск-команды", "type": "text"},
    "games": {"name": "🎮｜игровой-клуб", "type": "text"},
    
    # Творчество
    "cinema": {"name": "🎬｜кино-и-сериалы", "type": "text"},
    "art": {"name": "🖌️｜творческая-мастерская", "type": "text"},
    "books": {"name": "📚｜книги-и-подкасты", "type": "text"},
    
    # Служебные
    "archive": {"name": "📦｜архив", "type": "text"},
    "error": {"name": "🐛｜ошибки-бота", "type": "text"},
    "modlog": {"name": "🛡｜журнал-действий", "type": "text"},
    "alt_check": {"name": "🔍｜проверка-альтов", "type": "text"},
    
    # Голосовые
    "voice_main": {"name": "🔊 Главный зал", "type": "voice"},
    "voice_music": {"name": "🎵 Музыкальный салон", "type": "voice"},
    "voice_afk": {"name": "😴 Тихая комната", "type": "voice"},
    "voice_game_1": {"name": "🎯 Игровая #1", "type": "voice"},
    "voice_game_2": {"name": "🎯 Игровая #2", "type": "voice"},
    "voice_hub": {"name": "➕ Создать комнату", "type": "voice"},
    
    # Категории
    "category_welcome": {"name": "🏠 ВХОДНАЯ ЗОНА", "type": "category"},
    "category_chat": {"name": "💬 ОБЩЕНИЕ", "type": "category"},
    "category_games": {"name": "🎮 ИГРЫ", "type": "category"},
    "category_media": {"name": "🎬 ТВОРЧЕСТВО И МЕДИА", "type": "category"},
    "category_admin": {"name": "🏛️ СЛУЖЕБНАЯ", "type": "category"},
    "category_voice": {"name": "🎤 ГОЛОСОВЫЕ КАНАЛЫ", "type": "category"},
}

# =====================================================================
# ДЕФОЛТНЫЕ РОЛИ
# =====================================================================
DEFAULT_ROLES = {
    # Основные
    "newbie": {"name": "Новичок", "color": "#95A5A6"},
    "main": {"name": "🌸・Странник", "color": "#3498DB"},
    "mentor": {"name": "📜・Наставник", "color": "#F1C40F"},
    "alt_quarantine": {"name": "🕵️・Проверка", "color": "#E74C3C"},
    
    # Возрастные
    "age": {
        "Меньше 16": {"color": "#A8D5BA", "emoji": "🧒"},
        "16-17": {"color": "#85C1E9", "emoji": "🧑"},
        "18-24": {"color": "#2ECC71", "emoji": "👤"},
        "25-29": {"color": "#F39C12", "emoji": "🧓"},
        "30+": {"color": "#E74C3C", "emoji": "👴"}
    },
    
    # Гендерные
    "gender": {
        "male": {"name": "Воин", "color": "#5DADE2", "emoji": "⚔️"},
        "female": {"name": "Хранительница", "color": "#F1948A", "emoji": "🏮"},
        "other": {"name": "Дух", "color": "#AF7AC5", "emoji": "🌙"}
    }
}

# =====================================================================
# ДЕФОЛТНЫЕ НАСТРОЙКИ
# =====================================================================
DEFAULT_SETTINGS = {
    "inactive_hours": 1,
    "cooldown_enabled": False,
    "cooldown_hours": 6,
    "ai_greet_enabled": True,
    "quote_cd": 60,
    "max_chats_per_application": 3,
    "welcome_style": "modern",
    "structure_template": "neutral"
}

# =====================================================================
# ДЕФОЛТНЫЙ КОНФИГ (полный)
# =====================================================================
DEFAULT_CONFIG = {
    "channels": DEFAULT_CHANNELS,
    "roles": DEFAULT_ROLES,
    "settings": DEFAULT_SETTINGS,
    "welcome": {
        "style": "modern",
        "custom_title": None,
        "custom_description": None,
        "custom_color": None,
        "custom_footer": None
    },
    "structure": {
        "template": "neutral",
        "custom": None
    }
}
