import asyncpg
import asyncio
from typing import List, Dict, Optional, Any
from config import db_config
import logging

logger = logging.getLogger(__name__)

class Database:
    def __init__(self):
        self.pool = None
    
    async def create_pool(self):
        """Database pool yaratish"""
        try:
            self.pool = await asyncpg.create_pool(
                host=db_config.host,
                port=db_config.port,
                user=db_config.user,
                password=db_config.password,
                database=db_config.database,
                min_size=5,
                max_size=10
            )
            logger.info("Database pool yaratildi")
        except Exception as e:
            logger.error(f"Database pool yaratishda xato: {e}")
            raise

    async def close_pool(self):
        """Database pool yopish"""
        if self.pool:
            await self.pool.close()
            logger.info("Database pool yopildi")

    async def create_tables(self):
        """Barcha jadvallarni yaratish"""
        async with self.pool.acquire() as conn:
            # Adminlar jadvali
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS admins (
                    id SERIAL PRIMARY KEY,
                    user_id BIGINT UNIQUE NOT NULL,
                    username VARCHAR(100),
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """)
            
            # Majburiy obuna kanallari
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS channels (
                    id SERIAL PRIMARY KEY,
                    channel_id VARCHAR(50) NOT NULL,
                    channel_title VARCHAR(200) NOT NULL,
                    channel_url VARCHAR(200),
                    is_active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """)
            
            # Kinolar jadvali
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS movies (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(300) NOT NULL,
                    code VARCHAR(50) UNIQUE NOT NULL,
                    type VARCHAR(20) NOT NULL CHECK (type IN ('movie', 'series')),
                    image_url VARCHAR(500),
                    description TEXT,
                    request_count INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """)
            
            # Video linklar (kinolar uchun)
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS movie_links (
                    id SERIAL PRIMARY KEY,
                    movie_id INTEGER REFERENCES movies(id) ON DELETE CASCADE,
                    episode_number INTEGER DEFAULT 1,
                    video_url VARCHAR(500) NOT NULL,
                    quality VARCHAR(20) DEFAULT 'HD',
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """)
            
            # Foydalanuvchilar statistikasi
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    user_id BIGINT UNIQUE NOT NULL,
                    username VARCHAR(100),
                    first_name VARCHAR(100),
                    last_search VARCHAR(100),
                    search_count INTEGER DEFAULT 0,
                    joined_at TIMESTAMP DEFAULT NOW(),
                    last_active TIMESTAMP DEFAULT NOW()
                )
            """)
            
            logger.info("Barcha jadvallar muvaffaqiyatli yaratildi")

    async def ensure_migrations(self):
        """Eskirgan sxemalar uchun yetishmayotgan ustunlarni qo'shish"""
        async with self.pool.acquire() as conn:
            try:
                # users jadvali: last_active, search_count, last_search, first_name ustunlari bo'lmasa qo'shamiz
                await conn.execute("""
                    ALTER TABLE IF EXISTS users
                    ADD COLUMN IF NOT EXISTS last_active TIMESTAMP DEFAULT NOW(),
                    ADD COLUMN IF NOT EXISTS search_count INTEGER DEFAULT 0,
                    ADD COLUMN IF NOT EXISTS last_search VARCHAR(100),
                    ADD COLUMN IF NOT EXISTS first_name VARCHAR(100),
                    ADD COLUMN IF NOT EXISTS is_blocked BOOLEAN DEFAULT FALSE,
                    ADD COLUMN IF NOT EXISTS exempt_subscription BOOLEAN DEFAULT FALSE
                """)
            except Exception as e:
                logger.error(f"Migratsiya xatosi (users): {e}")
            try:
                # channels jadvali: is_active bo'lmasa qo'shish
                await conn.execute("""
                    ALTER TABLE IF EXISTS channels
                    ADD COLUMN IF NOT EXISTS is_active BOOLEAN DEFAULT TRUE
                """)
            except Exception as e:
                logger.error(f"Migratsiya xatosi (channels): {e}")
            try:
                # movies jadvali: request_count ustuni bo'lmasa qo'shish
                await conn.execute("""
                    ALTER TABLE IF EXISTS movies
                    ADD COLUMN IF NOT EXISTS request_count INTEGER DEFAULT 0
                """)
            except Exception as e:
                logger.error(f"Migratsiya xatosi (movies): {e}")
            try:
                # movie_links jadvali: quality ustuni bo'lmasa qo'shish
                await conn.execute("""
                    ALTER TABLE IF EXISTS movie_links
                    ADD COLUMN IF NOT EXISTS quality VARCHAR(20) DEFAULT 'HD'
                """)
            except Exception as e:
                logger.error(f"Migratsiya xatosi (movie_links): {e}")

    # ================ ADMIN METODLAR ================
    
    async def is_admin(self, user_id: int) -> bool:
        """Foydalanuvchi admin ekanligini tekshirish"""
        async with self.pool.acquire() as conn:
            result = await conn.fetchval(
                "SELECT EXISTS(SELECT 1 FROM admins WHERE user_id = $1)",
                user_id
            )
            return result

    async def add_admin(self, user_id: int, username: str = None) -> bool:
        """Yangi admin qo'shish"""
        async with self.pool.acquire() as conn:
            try:
                await conn.execute(
                    "INSERT INTO admins (user_id, username) VALUES ($1, $2) ON CONFLICT DO NOTHING",
                    user_id, username
                )
                return True
            except Exception as e:
                logger.error(f"Admin qo'shishda xato: {e}")
                return False

    async def get_admins(self) -> List[Dict]:
        """Barcha adminlar ro'yxati"""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch("SELECT * FROM admins ORDER BY created_at")
            return [dict(row) for row in rows]

    # ================ KANAL METODLAR ================
    
    async def add_channel(self, channel_id, title: str, url: str = None) -> bool:
        """Majburiy obuna kanali qo'shish"""
        async with self.pool.acquire() as conn:
            try:
                # Kanal ID'sini string sifatida saqlash
                channel_id_str = str(channel_id)
                
                logger.info(f"Kanal qo'shilmoqda: ID={channel_id_str}, title={title}")
                
                await conn.execute(
                    "INSERT INTO channels (channel_id, channel_title, channel_url) VALUES ($1, $2, $3)",
                    channel_id_str, title, url
                )
                logger.info("Kanal muvaffaqiyatli qo'shildi!")
                return True
            except Exception as e:
                logger.error(f"Kanal qo'shishda xato: {e}")
                logger.error(f"Channel ID: {channel_id}, title: {title}")
                return False

    async def get_active_channels(self) -> List[Dict]:
        """Faol majburiy obuna kanallari"""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT * FROM channels WHERE is_active = TRUE ORDER BY created_at"
            )
            return [dict(row) for row in rows]

    async def get_all_channels(self) -> List[Dict]:
        """Barcha kanallar (faol/nofaol)"""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT * FROM channels ORDER BY created_at DESC"
            )
            return [dict(row) for row in rows]

    async def remove_channel(self, channel_id) -> bool:
        """Kanalni o'chirish"""
        async with self.pool.acquire() as conn:
            try:
                channel_id_str = str(channel_id)
                result = await conn.execute(
                    "DELETE FROM channels WHERE channel_id = $1",
                    channel_id_str
                )
                return result != "DELETE 0"
            except Exception as e:
                logger.error(f"Kanal o'chirishda xato: {e}")
                return False

    async def deactivate_channel(self, channel_id) -> bool:
        """Kanalni nofaol qilish"""
        async with self.pool.acquire() as conn:
            try:
                channel_id_str = str(channel_id)
                await conn.execute(
                    "UPDATE channels SET is_active = FALSE WHERE channel_id = $1",
                    channel_id_str
                )
                return True
            except Exception as e:
                logger.error(f"Kanalni nofaol qilishda xato: {e}")
                return False

    async def activate_channel(self, channel_id) -> bool:
        """Kanalni faol qilish"""
        async with self.pool.acquire() as conn:
            try:
                channel_id_str = str(channel_id)
                await conn.execute(
                    "UPDATE channels SET is_active = TRUE WHERE channel_id = $1",
                    channel_id_str
                )
                return True
            except Exception as e:
                logger.error(f"Kanalni faol qilishda xato: {e}")
                return False

    # ================ KINO METODLAR ================
    
    async def add_movie(self, name: str, code: str, movie_type: str, 
                       image_url: str = None, description: str = None) -> Optional[int]:
        """Yangi kino/serial qo'shish"""
        async with self.pool.acquire() as conn:
            try:
                movie_id = await conn.fetchval(
                    "INSERT INTO movies (name, code, type, image_url, description) VALUES ($1, $2, $3, $4, $5) RETURNING id",
                    name, code, movie_type, image_url, description
                )
                return movie_id
            except Exception as e:
                logger.error(f"Kino qo'shishda xato: {e}")
                return None

    async def add_movie_link(self, movie_id: int, video_url: str, 
                           episode_number: int = 1, quality: str = 'HD') -> bool:
        """Kinoga video link qo'shish"""
        async with self.pool.acquire() as conn:
            try:
                await conn.execute(
                    "INSERT INTO movie_links (movie_id, episode_number, video_url, quality) VALUES ($1, $2, $3, $4)",
                    movie_id, episode_number, video_url, quality
                )
                return True
            except Exception as e:
                logger.error(f"Video link qo'shishda xato: {e}")
                return False

    async def get_movie_by_code(self, code: str) -> Optional[Dict]:
        """Kod orqali kinoni topish"""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM movies WHERE code = $1",
                code
            )
            return dict(row) if row else None

    async def get_movie_links(self, movie_id: int) -> List[Dict]:
        """Kino video linklarini olish"""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT * FROM movie_links WHERE movie_id = $1 ORDER BY episode_number",
                movie_id
            )
            return [dict(row) for row in rows]

    async def search_movies_by_name(self, name: str, limit: int = 10) -> List[Dict]:
        """Nom orqali kinolarni qidirish (AI uchun)"""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT * FROM movies WHERE name ILIKE $1 ORDER BY created_at DESC LIMIT $2",
                f"%{name}%", limit
            )
            return [dict(row) for row in rows]

    async def delete_movie(self, movie_id: int) -> bool:
        """Kinoni o'chirish"""
        async with self.pool.acquire() as conn:
            try:
                result = await conn.execute(
                    "DELETE FROM movies WHERE id = $1",
                    movie_id
                )
                return result != "DELETE 0"
            except Exception as e:
                logger.error(f"Kino o'chirishda xato: {e}")
                return False

    async def increment_movie_request_count(self, movie_id: int) -> None:
        """Kino so'ralganlar hisobini oshirish"""
        async with self.pool.acquire() as conn:
            await conn.execute(
                "UPDATE movies SET request_count = COALESCE(request_count,0) + 1 WHERE id = $1",
                movie_id
            )

    # ================ FOYDALANUVCHI METODLAR ================
    
    async def add_or_update_user(self, user_id: int, username: str = None, 
                               first_name: str = None) -> bool:
        """Foydalanuvchini qo'shish yoki yangilash"""
        async with self.pool.acquire() as conn:
            try:
                await conn.execute("""
                    INSERT INTO users (user_id, username, first_name) 
                    VALUES ($1, $2, $3)
                    ON CONFLICT (user_id) 
                    DO UPDATE SET 
                        username = EXCLUDED.username,
                        first_name = EXCLUDED.first_name,
                        last_active = NOW()
                """, user_id, username, first_name)
                return True
            except Exception as e:
                logger.error(f"Foydalanuvchi yangilashda xato: {e}")
                return False

    async def get_user(self, user_id: int) -> Dict:
        """Foydalanuvchi ma'lumotlarini olish"""
        async with self.pool.acquire() as conn:
            try:
                row = await conn.fetchrow(
                    "SELECT * FROM users WHERE user_id = $1", user_id
                )
                return dict(row) if row else None
            except Exception as e:
                logger.error(f"Foydalanuvchi ma'lumotlarini olishda xato: {e}")
                return None

    async def update_user_search(self, user_id: int, search_query: str) -> bool:
        """Foydalanuvchi qidiruvini yangilash"""
        async with self.pool.acquire() as conn:
            try:
                await conn.execute(
                    "UPDATE users SET last_search = $2, search_count = search_count + 1, last_active = NOW() WHERE user_id = $1",
                    user_id, search_query
                )
                return True
            except Exception as e:
                logger.error(f"Qidiruv yangilashda xato: {e}")
                return False

    async def get_bot_stats(self) -> Dict:
        """Bot statistikasi"""
        async with self.pool.acquire() as conn:
            total_users = await conn.fetchval("SELECT COUNT(*) FROM users")
            total_movies = await conn.fetchval("SELECT COUNT(*) FROM movies")
            total_series = await conn.fetchval("SELECT COUNT(*) FROM movies WHERE type = 'series'")
            active_channels = await conn.fetchval("SELECT COUNT(*) FROM channels WHERE is_active = TRUE")
            
            return {
                "total_users": total_users,
                "total_movies": total_movies,
                "total_series": total_series,
                "active_channels": active_channels
            }

    async def get_top_movies(self, limit: int = 10) -> List[Dict]:
        """Eng ko'p so'ralgan kinolar"""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT * FROM movies ORDER BY request_count DESC, created_at DESC LIMIT $1",
                limit
            )
            return [dict(row) for row in rows]

    async def list_users(self, limit: int = 20, offset: int = 0) -> List[Dict]:
        """Foydalanuvchilar ro'yxati (paginate)"""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT * FROM users ORDER BY last_active DESC NULLS LAST OFFSET $1 LIMIT $2",
                offset, limit
            )
            return [dict(row) for row in rows]

    async def set_user_blocked(self, user_id: int, blocked: bool) -> bool:
        """Foydalanuvchini bloklash/ochish"""
        async with self.pool.acquire() as conn:
            result = await conn.execute(
                "UPDATE users SET is_blocked = $2 WHERE user_id = $1",
                user_id, blocked
            )
            return result == "UPDATE 1"

    async def set_user_exempt(self, user_id: int, exempt: bool) -> bool:
        """Foydalanuvchini majburiy obunadan ozod qilish/yoki bekor qilish"""
        async with self.pool.acquire() as conn:
            result = await conn.execute(
                "UPDATE users SET exempt_subscription = $2 WHERE user_id = $1",
                user_id, exempt
            )
            return result == "UPDATE 1"

# Global database obyekti
db = Database()