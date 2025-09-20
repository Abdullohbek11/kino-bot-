from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
# aiofiles o'chirilgan (rasm qidirish uchun kerak edi)
import logging

from database import db
from keyboards.inline import create_episodes_keyboard, create_movie_results_keyboard, create_admin_entry_inline_keyboard
from keyboards.reply import create_admin_entry_keyboard
from config import MESSAGES
# Rasm qidirish o'chirilgan

logger = logging.getLogger(__name__)

# FSM holatlari
class UserStates(StatesGroup):
    waiting_for_code = State()

# Router yaratish
router = Router()

@router.message(CommandStart())
async def start_handler(message: Message, state: FSMContext):
    """Start komandasi handler'i"""
    user_id = message.from_user.id
    username = message.from_user.username
    first_name = message.from_user.first_name
    
    # Foydalanuvchini bazaga qo'shish
    await db.add_or_update_user(user_id, username, first_name)
    
    # Faqat adminlarga bitta kirish tugmasi ko'rsatiladi
    show_admin_btn = await db.is_admin(user_id)
    # Adminlarga inline tugma bilan, boshqalarga tugmasiz xabar
    if show_admin_btn:
        await message.answer(text=MESSAGES["start"], reply_markup=create_admin_entry_inline_keyboard())
    else:
        await message.answer(text=MESSAGES["start"]) 
    
    # FSM holatini tozalash
    await state.clear()

@router.message(F.text == "🔍 Kino qidirish")
async def search_movie_handler(message: Message, state: FSMContext):
    """Kino qidirish tugmasi handler'i"""
    await message.answer(
        "🔍 Qidirish: kino kodini yuboring (masalan: 1001)."
    )
    await state.set_state(UserStates.waiting_for_code)

@router.message(F.text == "📱 Bot haqida")
async def about_bot_handler(message: Message):
    """Bot haqida ma'lumot"""
    about_text = (
        "🎬 <b>HD Kinolar Bot</b>\n\n"
        "🔸 Kinolarni kod orqali qidiring\n"
        "🔸 Kino kodini kiriting\n"
        "🔸 HD sifatdagi video linklar\n"
        "🔸 Seriallar qismma-qism\n\n"
        "💻 <b>Texnologiyalar:</b>\n"
        "• Python + Aiogram\n"
        "• PostgreSQL\n"
        "• OpenCV AI\n\n"
        "📞 Murajaat: @admin"
    )
    await message.answer(about_text, parse_mode="HTML")

@router.message(F.text == "📞 Bog'lanish")
async def contact_handler(message: Message):
    """Bog'lanish ma'lumotlari"""
    contact_text = (
        "📞 <b>Bog'lanish</b>\n\n"
        "👨‍💼 Admin: @admin\n"
        "📱 Kanal: @hd_kinolar_channel\n"
        "💌 Email: admin@hdkinolar.uz\n\n"
        "🕒 Ish vaqti: 24/7\n"
        "⚡ Tezkor javob"
    )
    await message.answer(contact_text, parse_mode="HTML")

@router.message(UserStates.waiting_for_code, F.text)
async def process_movie_code(message: Message, state: FSMContext):
    """Kino kodi orqali qidirish"""
    code = message.text.strip()
    user_id = message.from_user.id
    
    # Bazaga qidiruv so'zini saqlash
    await db.update_user_search(user_id, code)
    
    # Avval kod bo'yicha aniq qidiruv, bo'lmasa nom bo'yicha qidirish
    movie = await db.get_movie_by_code(code)
    if not movie:
        # Nom bo'yicha qidirish - birinchi topilganini to'g'ridan-to'g'ri ko'rsatish
        results = await db.search_movies_by_name(code, limit=1)
        if results:
            movie = results[0]  # Birinchi topilgan kinoni olish
        else:
            await message.answer(MESSAGES["movie_not_found"])
            return
    
    # Kino turi bo'yicha javob berish
    if movie['type'] == 'movie':
        # Oddiy kino uchun
        links = await db.get_movie_links(movie['id'])
        logger.info(f"[USER] Kino {movie['code']} uchun {len(links)} ta link topildi")
        if links:
            video_url = links[0]['video_url']
            logger.info(f"[USER] Video URL: {video_url[:50]}...")
            caption = (
                f"🎬 <b>{movie['name']}</b>\n"
                f"🔢 Kod: <b>{movie['code']}</b>\n\n"
                f"📺 HD Sifat"
            )
            
            await message.answer_video(
                video=video_url,
                caption=caption,
                parse_mode="HTML"
            )
            # So'rov hisoblagichini oshirish
            await db.increment_movie_request_count(movie['id'])
        else:
            logger.warning(f"[USER] Kino {movie['code']} uchun hech qanday link topilmadi!")
            await message.answer("❌ Bu kino uchun video link topilmadi!")
            
    elif movie['type'] == 'series':
        # Serial uchun qismlar ro'yxati
        links = await db.get_movie_links(movie['id'])
        if links:
            keyboard = create_episodes_keyboard(links)
            await message.answer(
                f"📺 <b>{movie['name']}</b>\n\n"
                f"Jami {len(links)} ta qism mavjud. Qaysi qismni ko'rmoqchisiz?",
                reply_markup=keyboard,
                parse_mode="HTML"
            )
            # Serial sahifasini ko'rish ham so'rov sifatida hisoblanadi
            await db.increment_movie_request_count(movie['id'])
        else:
            await message.answer("❌ Bu serial uchun qismlar topilmadi!")
    
    await state.clear()

# Rasm qidirish handler'i o'chirilgan

@router.callback_query(F.data.startswith("movie_"))
async def movie_callback_handler(callback: CallbackQuery):
    """Kino tanlash callback handler"""
    try:
        code = callback.data.replace("movie_", "")
        
        movie = await db.get_movie_by_code(code)
        if not movie:
            await callback.answer("❌ Kino topilmadi!", show_alert=True)
            return
    except Exception as e:
        logger.warning(f"Movie callback xatosi: {e}")
        try:
            await callback.answer("❌ Xato yuz berdi!", show_alert=True)
        except:
            pass
        return
    
    # Kino turi bo'yicha javob
    if movie['type'] == 'movie':
        links = await db.get_movie_links(movie['id'])
        if links:
            video_url = links[0]['video_url']
            caption = (
                f"🎬 <b>{movie['name']}</b>\n"
                f"🔢 Kod: <b>{movie['code']}</b>\n\n"
                f"📺 HD Sifat"
            )
            
            await callback.message.answer_video(
                video=video_url,
                caption=caption,
                parse_mode="HTML"
            )
            # So'rov hisoblagichini oshirish
            await db.increment_movie_request_count(movie['id'])
        else:
            await callback.answer("❌ Video link topilmadi!", show_alert=True)
            
    elif movie['type'] == 'series':
        links = await db.get_movie_links(movie['id'])
        if links:
            # Serial uchun ham birinchi qismni to'g'ridan-to'g'ri yuborish
            video_url = links[0]['video_url']
            caption = (
                f"📺 <b>{movie['name']}</b>\n"
                f"🔢 Kod: <b>{movie['code']}</b>\n"
                f"📺 1-qism\n\n"
                f"📺 HD Sifat"
            )
            
            await callback.message.answer_video(
                video=video_url,
                caption=caption,
                parse_mode="HTML"
            )
            # So'rov hisoblagichini oshirish
            await db.increment_movie_request_count(movie['id'])
        else:
            await callback.answer("❌ Qismlar topilmadi!", show_alert=True)
    
    try:
        await callback.answer()
    except Exception as e:
        logger.warning(f"Callback answer xatosi: {e}")
        pass

@router.callback_query(F.data.startswith("episode_"))
async def episode_callback_handler(callback: CallbackQuery):
    """Serial qismi tanlash callback handler"""
    episode_id = int(callback.data.replace("episode_", ""))
    
    # Episode ma'lumotlarini bazadan olish
    async with db.pool.acquire() as conn:
        episode = await conn.fetchrow(
            "SELECT ml.*, m.name as movie_name FROM movie_links ml "
            "JOIN movies m ON ml.movie_id = m.id WHERE ml.id = $1",
            episode_id
        )
    
    if not episode:
        await callback.answer("❌ Qism topilmadi!", show_alert=True)
        return
    
    caption = (
        f"📺 <b>{episode['movie_name']}</b>\n"
        f"🔢 {episode['episode_number']}-qism\n"
        f"🎬 {episode['quality']} Sifat"
    )
    
    try:
        await callback.message.answer_video(
            video=episode['video_url'],
            caption=caption,
            parse_mode="HTML"
        )
        await callback.answer("✅ Video yuborildi!")
    except Exception as e:
        logger.error(f"Video yuborishda xato: {e}")
        await callback.answer("❌ Video yuborishda xato!", show_alert=True)

@router.callback_query(F.data == "check_subscription")
async def check_subscription_callback(callback: CallbackQuery):
    """Obuna holatini qayta tekshirish"""
    user_id = callback.from_user.id
    bot = callback.bot
    
    # Faqat ozod qilinganlar uchun tekshirish shart emas
    async with db.pool.acquire() as conn:
        user_row = await conn.fetchrow(
            "SELECT exempt_subscription FROM users WHERE user_id = $1",
            user_id
        )
    if user_row and user_row.get('exempt_subscription'):
        await callback.answer("✅ Ozod qilingansiz!", show_alert=True)
        await callback.message.edit_text(
            MESSAGES["start"],
            reply_markup=None
        )
        # Admin bo'lsa, admin panel tugmasini yuborish
        if await db.is_admin(user_id):
            await callback.message.answer("Admin panelga kirish:", reply_markup=create_admin_entry_inline_keyboard())
        return
    
    # Faol kanallarni olish
    channels = await db.get_active_channels()
    
    # Agar faol majburiy kanallar yo'q bo'lsa
    if not channels:
        await callback.answer("✅ Obuna tasdiqlandi!", show_alert=True)
        await callback.message.edit_text(
            MESSAGES["start"],
            reply_markup=None
        )
        return
    
    # Har bir kanalga obuna tekshirish
    not_subscribed_channels = []
    
    for channel in channels:
        try:
            # Kanal ID'sini integer'ga o'tkazish
            channel_id = int(channel['channel_id'])
            member = await bot.get_chat_member(
                chat_id=channel_id,
                user_id=user_id
            )
            # Agar foydalanuvchi obuna bo'lmagan bo'lsa
            if member.status in ['left', 'kicked']:
                not_subscribed_channels.append(channel)
        except Exception as e:
            # Xato bo'lsa, kanalni nofaol qilish
            print(f"Kanal tekshirishda xato: {e}")
            await db.deactivate_channel(channel['channel_id'])
            # Bu kanalni tekshirishdan chiqarish
            continue
    
    # Agar obuna bo'lmagan kanallar mavjud bo'lsa
    if not_subscribed_channels:
        keyboard = create_subscription_keyboard(not_subscribed_channels)
        await callback.answer("❌ Hali ham ba'zi kanallarga obuna bo'lmagansiz!", show_alert=True)
        await callback.message.edit_text(
            text=MESSAGES["not_subscribed"],
            reply_markup=keyboard
        )
    else:
        # Barcha kanallarga obuna bo'lgan
        await callback.answer("✅ Obuna tasdiqlandi!", show_alert=True)
        await callback.message.edit_text(
            MESSAGES["start"],
            reply_markup=None
        )

# Boshqa xabar turlari uchun
@router.message(StateFilter(None))
async def handle_other_messages(message: Message, state: FSMContext):
    """Boshqa xabarlar uchun handler - faqat obuna bo'lgan foydalanuvchilar uchun"""
    current_state = await state.get_state()
    
    # Agar admin FSM jarayonida bo'lsa, bu router aralashmasin
    if current_state and "AdminStates" in str(current_state):
        return

    # Obuna tekshiruvi - agar middleware o'tkazib yuborgan bo'lsa, bu yerda ham tekshirish
    user_id = message.from_user.id
    
    # Ozod qilingan foydalanuvchilar uchun tekshirish shart emas
    async with db.pool.acquire() as conn:
        user_row = await conn.fetchrow(
            "SELECT exempt_subscription FROM users WHERE user_id = $1",
            user_id
        )
    if user_row and user_row.get('exempt_subscription'):
        # Ozod qilingan foydalanuvchi - davom etish
        pass
    else:
        # Obuna tekshiruvi
        channels = await db.get_active_channels()
        if channels:
            not_subscribed_channels = []
            for channel in channels:
                try:
                    channel_id = int(channel['channel_id'])
                    member = await message.bot.get_chat_member(
                        chat_id=channel_id,
                        user_id=user_id
                    )
                    if member.status in ['left', 'kicked']:
                        not_subscribed_channels.append(channel)
                except Exception as e:
                    print(f"Kanal tekshirishda xato: {e}")
                    await db.deactivate_channel(channel['channel_id'])
                    continue
            
            if not_subscribed_channels:
                keyboard = create_subscription_keyboard(not_subscribed_channels)
                await message.answer(
                    text=MESSAGES["not_subscribed"],
                    reply_markup=keyboard
                )
                return

    if current_state == UserStates.waiting_for_code:
        # Agar kod kutilayotgan bo'lsa
        await process_movie_code(message, state)
    else:
        # Avtomatik qidirish: yuborilgan matnni kod/nom sifatida urinish
        if message.text and message.text.strip():
            await process_movie_code(message, state)
        else:
            await message.answer(
                "🤖 Men sizni tushunmadim.\n\n"
                "🔍 Kino qidirish uchun: kino kodini yuboring."
            )