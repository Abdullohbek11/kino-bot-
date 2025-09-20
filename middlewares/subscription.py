import logging
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, CallbackQuery, Message
from typing import Callable, Dict, Any, Awaitable
from database import Database

logger = logging.getLogger(__name__)

class SubscriptionMiddleware(BaseMiddleware):
    def __init__(self, db: Database, bot):
        self.db = db
        self.bot = bot

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        # Faqat Message va CallbackQuery uchun tekshirish
        if not isinstance(event, (Message, CallbackQuery)):
            return await handler(event, data)

        # Foydalanuvchi ID ni olish
        if isinstance(event, Message):
            user_id = event.from_user.id
            message = event
        else:  # CallbackQuery
            user_id = event.from_user.id
            message = event.message

        # Foydalanuvchini ma'lumotlar bazasiga qo'shish
        await self.db.add_or_update_user(user_id, event.from_user.username, event.from_user.first_name)

        # Admin tekshiruvi - agar admin bo'lsa, obuna tekshiruvini o'tkazib yuborish
        if await self.db.is_admin(user_id):
            logger.info(f"Admin foydalanuvchi: {user_id}, obuna tekshiruvi o'tkazib yuborilmoqda")
            return await handler(event, data)

        # Foydalanuvchi ma'lumotlarini olish
        user = await self.db.get_user(user_id)
        if not user:
            logger.error(f"Foydalanuvchi topilmadi: {user_id}")
            return await handler(event, data)

        # Agar foydalanuvchi bloklangan bo'lsa
        if user.get('is_blocked', False):
            logger.info(f"Bloklangan foydalanuvchi: {user_id}")
            if isinstance(event, Message):
                await message.answer("❌ Siz bloklangansiz!")
            return

        # Agar foydalanuvchi obuna tekshiruvidan ozod qilingan bo'lsa
        if user.get('exempt_subscription', False):
            logger.info(f"Obuna tekshiruvidan ozod qilingan foydalanuvchi: {user_id}")
            return await handler(event, data)

        # Faol kanallarni olish
        active_channels = await self.db.get_active_channels()
        logger.info(f"Faol kanallar soni: {len(active_channels)}")

        # Agar faol kanallar yo'q bo'lsa
        if not active_channels:
            logger.info("Faol kanallar yo'q, obuna tekshiruvi o'tkazib yuborilmoqda")
            return await handler(event, data)

        # Har bir kanal uchun obuna tekshiruvi
        not_subscribed_channels = []
        
        for channel in active_channels:
            channel_id_str = channel['channel_id']
            logger.info(f"Kanal tekshirilmoqda: {channel_id_str}")
            
            try:
                # Kanal ID ni tekshirish va formatlash
                if channel_id_str.startswith('@'):
                    # Username format (@channel_name)
                    chat_id = channel_id_str
                    logger.info(f"Kanal username formatda: {chat_id}")
                else:
                    # ID format (-1001234567890)
                    chat_id = int(channel_id_str)
                    logger.info(f"Kanal ID int formatda: {chat_id}")
                
                # Foydalanuvchining kanal a'zoligini tekshirish
                member = await self.bot.get_chat_member(chat_id=chat_id, user_id=user_id)
                logger.info(f"Foydalanuvchi holati: {member.status}")
                
                # Maxfiy kanallar uchun maxsus tekshirish
                # Agar foydalanuvchi obuna bo'lmagan bo'lsa
                if member.status in ['left', 'kicked']:
                    not_subscribed_channels.append(channel)
                    logger.info(f"Foydalanuvchi kanalga obuna emas: {chat_id}")
                elif member.status in ['member', 'administrator', 'creator']:
                    # Faol a'zolik holatlari
                    logger.info(f"Foydalanuvchi kanalga obuna: {chat_id} (holat: {member.status})")
                elif member.status == 'restricted':
                    # Qo'shilish so'rovi yuborilgan, lekin hali qabul qilinmagan
                    logger.info(f"Foydalanuvchi qo'shilish so'rovini yuborgan: {chat_id}")
                    not_subscribed_channels.append({
                        **channel,
                        'join_request': True,
                        'error_message': 'Qo\'shilish so\'rovi yuborilgan - admin qabul qilishini kuting'
                    })
                else:
                    # Boshqa holatlar uchun ham obuna deb hisoblash
                    logger.info(f"Foydalanuvchi kanalga obuna (noma'lum holat): {chat_id} (holat: {member.status})")
                    
            except Exception as e:
                # Xato bo'lsa, kanalni obuna bo'lmagan deb hisoblash
                logger.error(f"Kanal tekshirishda xato: {e}")
                
                # Maxfiy kanal uchun maxsus xato xabari
                if "chat not found" in str(e).lower():
                    logger.info(f"Maxfiy kanal topilmadi yoki bot admin emas: {channel_id_str}")
                    # Maxfiy kanal uchun xato xabari qo'shish
                    not_subscribed_channels.append({
                        **channel,
                        'error_message': 'Maxfiy kanal - admin tomonidan qo\'shilish kerak'
                    })
                elif "user not found" in str(e).lower():
                    logger.info(f"Foydalanuvchi topilmadi: {channel_id_str}")
                    not_subscribed_channels.append(channel)
                else:
                    logger.info(f"Boshqa xato, obuna bo'lmagan deb hisoblanadi: {channel_id_str}")
                    not_subscribed_channels.append(channel)
                continue
        
        logger.info(f"Obuna bo'lmagan kanallar soni: {len(not_subscribed_channels)}")
        
        # Agar obuna bo'lmagan kanallar mavjud bo'lsa
        if not_subscribed_channels:
            logger.info("Foydalanuvchi barcha kanallarga obuna emas")
            
            # Inline tugma yaratish
            from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
            
            # Obuna xabari
            channels_text = "☑ Botdan foydalanish uchun quyidagi kanallarga obuna bo'ling:"
            
            # Maxfiy kanal va qo'shilish so'rovi xabarlari
            has_private_channel = any(channel.get('error_message') and not channel.get('join_request') for channel in not_subscribed_channels)
            has_join_request = any(channel.get('join_request') for channel in not_subscribed_channels)
            
            if has_private_channel:
                channels_text += "\n\n🔒 Maxfiy kanallar uchun admin tomonidan qo'shilish kerak!"
            
            if has_join_request:
                channels_text += "\n\n⏳ Qo'shilish so'rovi yuborilgan kanallar uchun admin qabul qilishini kuting!"
            
            # Inline tugma yaratish
            keyboard = InlineKeyboardMarkup(inline_keyboard=[])
            
            for channel in not_subscribed_channels:
                if channel.get('channel_url'):
                    # Kanal nomi va tugma
                    button_text = channel['channel_title']
                    if channel.get('join_request'):
                        button_text += " ⏳"
                    elif channel.get('error_message'):
                        button_text += " 🔒"
                    keyboard.inline_keyboard.append([
                        InlineKeyboardButton(
                            text=button_text,
                            url=channel['channel_url']
                        )
                    ])
            
            # Obunani tekshirish tugmasi
            keyboard.inline_keyboard.append([
                InlineKeyboardButton(
                    text="✅ Obunani tekshirish",
                    callback_data="check_subscription"
                )
            ])
            
            # Xabarni yuborish
            if isinstance(event, Message):
                await message.answer(channels_text, reply_markup=keyboard)
            else:  # CallbackQuery
                try:
                    await message.edit_text(channels_text, reply_markup=keyboard)
                except:
                    await message.answer(channels_text, reply_markup=keyboard)
            
            # CallbackQuery bo'lsa, javob berish
            if isinstance(event, CallbackQuery):
                try:
                    await event.answer("Avval kanallarga obuna bo'ling!")
                except:
                    pass
            
            return
        
        # Agar barcha kanallarga obuna bo'lgan bo'lsa
        logger.info("Barcha kanallarga obuna bo'lgan, davom etilmoqda")
        return await handler(event, data)