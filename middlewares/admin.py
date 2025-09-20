from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery
from database import db

class AdminMiddleware(BaseMiddleware):
    """Admin huquqlarini tekshirish middleware"""
    
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        # Faqat Message va CallbackQuery'lar uchun tekshirish
        if not isinstance(event, (Message, CallbackQuery)):
            return await handler(event, data)
        
        user_id = event.from_user.id
        
        # Admin ekanligini tekshirish
        if not await db.is_admin(user_id):
            if isinstance(event, Message):
                await event.answer("❌ Sizda admin huquqlari yo'q!")
            elif isinstance(event, CallbackQuery):
                await event.answer("❌ Sizda admin huquqlari yo'q!", show_alert=True)
            return
        
        # Admin bo'lsa, davom etish
        return await handler(event, data)