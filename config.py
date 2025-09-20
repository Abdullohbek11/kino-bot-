import os
from dataclasses import dataclass
from typing import List
from dotenv import load_dotenv

load_dotenv()

@dataclass
class DatabaseConfig:
    """Database konfiguratsiyasi"""
    host: str = os.getenv("DB_HOST", "localhost")
    port: int = int(os.getenv("DB_PORT", "5432"))
    user: str = os.getenv("DB_USER", "postgres")
    password: str = os.getenv("DB_PASSWORD", "")
    database: str = os.getenv("DB_NAME", "hd_kinolar_bot")

@dataclass 
class BotConfig:
    """Bot asosiy konfiguratsiyasi"""
    token: str = os.getenv("BOT_TOKEN", "")
    admin_ids: List[int] = None
    bot_active: bool = True
    
    def __post_init__(self):
        # Admin ID'larni string'dan list'ga o'tkazish
        if self.admin_ids is None:
            admin_str = os.getenv("ADMIN_IDS", "")
            self.admin_ids = [int(x) for x in admin_str.split(",") if x.strip()]

# Global config obyekti
config = BotConfig()
db_config = DatabaseConfig()

# Bot xabarlari
MESSAGES = {
    "start": "🎬 Kino Bot'ga xush kelibsiz!\n\n📱 Kinolarni kod yoki nom bo'yicha qidirishingiz mumkin.",
    "not_subscribed": "❌ Botdan foydalanish uchun quyidagi kanallarga obuna bo'ling:",
    "subscribe_button": "✅ Obunani tekshirish",
    "movie_not_found": "❌ Bu kodli kino topilmadi!",
    "send_movie_code": "🔍 Kino kodini yuboring:",
    "admin_panel": "👨‍💼 Admin paneli",
    "bot_stats": "📊 Bot statistikasi"
}