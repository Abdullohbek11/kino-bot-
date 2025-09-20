import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from config import config
from database import db
from handlers import user, admin
from middlewares.subscription import SubscriptionMiddleware
# Logging sozlash
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def main():
    """Botni ishga tushirish"""
    
    # Bot va Dispatcher yaratish
    bot = Bot(token=config.token)
    
    dp = Dispatcher()
    
    # Database ulanish
    try:
        await db.create_pool()
        await db.create_tables()
        # Eskirgan bazalarda kerakli ustunlarni qo'shish
        await db.ensure_migrations()
        logger.info("Database ulanishi muvaffaqiyatli o'rnatildi")
    except Exception as e:
        logger.error(f"Database ulanish xatosi: {e}")
        return
    
    # Dastlabki adminlarni ENV'dan qo'shish
    try:
        if getattr(config, 'admin_ids', None):
            for admin_id in config.admin_ids:
                await db.add_admin(admin_id)
            logger.info(f"Adminlar ro'yxati yangilandi: {len(config.admin_ids)} ta")
    except Exception as e:
        logger.error(f"Dastlabki adminlarni qo'shishda xato: {e}")
    
    # Middleware'larni ro'yxatdan o'tkazish
    dp.message.middleware(SubscriptionMiddleware(db, bot))
    dp.callback_query.middleware(SubscriptionMiddleware(db, bot))
    
    # Handler'larni ro'yxatdan o'tkazish
    dp.include_router(user.router)
    dp.include_router(admin.router)
    
    # Botni ishga tushirish
    try:
        logger.info("Bot ishga tushirildi...")
        await dp.start_polling(bot, skip_updates=True)
    except Exception as e:
        logger.error(f"Bot ishga tushirishda xato: {e}")
    finally:
        await db.close_pool()
        logger.info("Database ulanishi yopildi")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot to'xtatildi")
    except Exception as e:
        logger.error(f"Asosiy xato: {e}")