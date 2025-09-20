from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import logging

from database import db
from keyboards.inline import create_admin_main_keyboard, create_admin_channels_keyboard, create_cancel_keyboard
from middlewares.admin import AdminMiddleware

logger = logging.getLogger(__name__)

# Admin FSM holatlari
class AdminStates(StatesGroup):
    waiting_movie_name = State()
    waiting_movie_code = State()
    waiting_movie_links = State()
    waiting_delete_movie = State()
    waiting_delete_movie_code = State()
    waiting_channel_id = State()
    waiting_channel_title = State()
    waiting_channel_url = State()
    waiting_channel_delete_id = State()
    waiting_channel_activate_id = State()
    waiting_channel_deactivate_id = State()

# Router yaratish va admin middleware qo'shish
router = Router()
router.message.middleware(AdminMiddleware())
router.callback_query.middleware(AdminMiddleware())

@router.message(F.text == "👨‍💼 Admin panel")
@router.message(Command("admin"))
async def admin_panel_handler(message: Message):
    """Admin panel"""
    keyboard = create_admin_main_keyboard()
    await message.answer(
        "👨‍💼 <b>Admin Panel</b>\n\n"
        "Quyidagi tugmalardan birini tanlang:",
        reply_markup=keyboard,
        parse_mode="HTML"
    )

@router.callback_query(F.data == "admin_main")
async def admin_main_callback(callback: CallbackQuery):
    """Admin asosiy menu"""
    keyboard = create_admin_main_keyboard()
    await callback.message.edit_text(
        "👨‍💼 <b>Admin Panel</b>\n\n"
        "Quyidagi tugmalardan birini tanlang:",
        reply_markup=keyboard,
        parse_mode="HTML"
    )
    try:
        await callback.answer()
    except Exception as e:
        logger.warning(f"Callback answer xatosi: {e}")
        pass

@router.callback_query(F.data == "admin_add_movie")
async def admin_add_movie_callback(callback: CallbackQuery, state: FSMContext):
    """Kino qo'shish jarayonini boshlash"""
    await callback.message.edit_text(
        "🎬 <b>Yangi kino qo'shish</b>\n\n"
        "Kino nomini kiriting:",
        reply_markup=create_cancel_keyboard(),
        parse_mode="HTML"
    )
    await state.set_state(AdminStates.waiting_movie_name)
    try:
        await callback.answer()
    except Exception as e:
        logger.warning(f"Callback answer xatosi: {e}")
        pass

@router.callback_query(F.data == "admin_list_movies")
async def admin_list_movies_callback(callback: CallbackQuery):
    """Kinolar ro'yxati - faqat matn, inline tugmalar yo'q"""
    try:
        # Barcha kinolarni olish
        async with db.pool.acquire() as conn:
            rows = await conn.fetch("SELECT * FROM movies ORDER BY created_at DESC")
            movies = [dict(row) for row in rows]
        
        if not movies:
            await callback.message.edit_text(
                "📋 <b>Kinolar ro'yxati</b>\n\n"
                "❌ Hech qanday kino topilmadi.",
                reply_markup=create_admin_main_keyboard(),
                parse_mode="HTML"
            )
        else:
            movies_text = f"📋 <b>Kinolar ro'yxati</b>\n\nJami: {len(movies)} ta kino\n\n"
            
            # Har bir kinoni ko'rsatish
            for i, movie in enumerate(movies, 1):
                # Sana formatlash
                created_date = movie['created_at'].strftime("%d.%m.%Y")
                movies_text += f"{i}. <b>{movie['name']}</b>\n"
                movies_text += f"   📅 {created_date} | 🔢 {movie['code']}\n\n"
            
            # Agar matn juda uzun bo'lsa, qisqartirish
            if len(movies_text) > 4000:
                movies_text = movies_text[:3900] + "\n\n... (ro'yxat juda uzun)"
            
            await callback.message.edit_text(
                movies_text,
                reply_markup=create_admin_main_keyboard(),
                parse_mode="HTML"
            )
    except Exception as e:
        logger.error(f"Kinolar ro'yxatini olishda xato: {e}")
        await callback.answer("❌ Kinolar ro'yxatini olishda xato!", show_alert=True)
    
    try:
        await callback.answer()
    except Exception as e:
        logger.warning(f"Callback answer xatosi: {e}")
        pass


@router.callback_query(F.data == "admin_delete_movie")
async def admin_delete_movie_callback(callback: CallbackQuery, state: FSMContext):
    """Kino o'chirish - kod kiritish"""
    await callback.message.edit_text(
        "🗑 <b>Kino o'chirish</b>\n\n"
        "O'chiriladigan kinoning kodini yuboring:",
        reply_markup=create_cancel_keyboard(),
        parse_mode="HTML"
    )
    await state.set_state(AdminStates.waiting_delete_movie_code)
    try:
        await callback.answer()
    except Exception as e:
        logger.warning(f"Callback answer xatosi: {e}")
        pass

@router.message(AdminStates.waiting_delete_movie_code)
async def process_delete_movie_code(message: Message, state: FSMContext):
    """Kino o'chirish - kodni qayta ishlash"""
    try:
        code = message.text.strip()
        
        # Kino kodini tekshirish
        movie = await db.get_movie_by_code(code)
        if not movie:
            await message.answer(
                f"❌ <b>{code}</b> kodli kino topilmadi!\n\n"
                "Boshqa kod yuboring yoki bekor qiling:",
                reply_markup=create_cancel_keyboard(),
                parse_mode="HTML"
            )
            return
        
        # Kinoni o'chirish
        success = await db.delete_movie(movie['id'])
        
        if success:
            await message.answer(
                f"✅ <b>{movie['name']}</b> (kod: {movie['code']}) muvaffaqiyatli o'chirildi!",
                reply_markup=create_admin_main_keyboard(),
                parse_mode="HTML"
            )
        else:
            await message.answer(
                "❌ Kino o'chirishda xato yuz berdi!",
                reply_markup=create_admin_main_keyboard(),
                parse_mode="HTML"
            )
        
        await state.clear()
        
    except Exception as e:
        logger.error(f"Kino o'chirishda xato: {e}")
        await message.answer(
            "❌ Xato yuz berdi!",
            reply_markup=create_admin_main_keyboard(),
            parse_mode="HTML"
        )
        await state.clear()

@router.callback_query(F.data.startswith("delete_movie_"))
async def delete_movie_callback(callback: CallbackQuery):
    """Kinoni o'chirish - ro'yxatdan"""
    try:
        movie_id = int(callback.data.replace("delete_movie_", ""))
        
        # Kino ma'lumotlarini olish
        async with db.pool.acquire() as conn:
            movie = await conn.fetchrow("SELECT * FROM movies WHERE id = $1", movie_id)
            if not movie:
                await callback.answer("❌ Kino topilmadi!", show_alert=True)
                return
            
            movie = dict(movie)
        
        # Kinoni o'chirish
        success = await db.delete_movie(movie_id)
        
        if success:
            await callback.message.edit_text(
                f"✅ <b>{movie['name']}</b> (kod: {movie['code']}) o'chirildi!",
                reply_markup=create_admin_main_keyboard(),
                parse_mode="HTML"
            )
        else:
            await callback.answer("❌ O'chirishda xato!", show_alert=True)
        
    except Exception as e:
        logger.error(f"Kino o'chirishda xato: {e}")
        await callback.answer("❌ Xato!", show_alert=True)
    
    try:
        await callback.answer()
    except Exception as e:
        logger.warning(f"Callback answer xatosi: {e}")
        pass

@router.callback_query(F.data == "admin_settings")
async def admin_settings_callback(callback: CallbackQuery):
    """Sozlamalar sahifasi (oddiy placeholder)"""
    text = (
        "⚙️ <b>Sozlamalar</b>\n\n"
        "Bu bo'limda yaqin orada qo'shimcha sozlamalar bo'ladi."
    )
    await callback.message.edit_text(text, reply_markup=create_admin_main_keyboard(), parse_mode="HTML")
    try:
        await callback.answer()
    except Exception as e:
        logger.warning(f"Callback answer xatosi: {e}")
        pass

@router.message(AdminStates.waiting_movie_name, F.text)
async def process_movie_name(message: Message, state: FSMContext):
    """Kino nomini qabul qilish"""
    movie_name = message.text.strip()
    logger.info(f"[ADMIN] Kino nomi qabul qilindi: {movie_name}")
    await state.update_data(movie_name=movie_name)
    
    await message.answer(
        f"📝 Kino nomi: <b>{movie_name}</b>\n\n"
        "Endi kino kodini kiriting (masalan: 1001):",
        reply_markup=create_cancel_keyboard(),
        parse_mode="HTML"
    )
    logger.info("[ADMIN] Kino kodi so'raldi")
    await state.set_state(AdminStates.waiting_movie_code)

@router.message(AdminStates.waiting_movie_code, F.text)
async def process_movie_code(message: Message, state: FSMContext):
    """Kino kodini qabul qilish"""
    movie_code = message.text.strip()
    logger.info(f"[ADMIN] Kino kodi keldi: {movie_code}")
    
    # Kod takrorlanmasligini tekshirish
    existing_movie = await db.get_movie_by_code(movie_code)
    if existing_movie:
        await message.answer(
            f"❌ <b>{movie_code}</b> kodi allaqachon mavjud!\n\n"
            "Boshqa kod kiriting:",
            reply_markup=create_cancel_keyboard(),
            parse_mode="HTML"
        )
        return
    
    # Endi default: oddiy kino (bitta video)
    await state.update_data(movie_code=movie_code, movie_type='movie')
    
    instruction = "Video linkini yuboring (masalan: https://...mp4)"
    await message.answer(
        f"🔢 Kino kodi: <b>{movie_code}</b>\n\n" + instruction,
        reply_markup=create_cancel_keyboard(),
        parse_mode="HTML"
    )
    await state.set_state(AdminStates.waiting_movie_links)

# Kino turi so'ralmaydi, default 'series'.

@router.message(AdminStates.waiting_movie_links, F.text)
async def process_movie_links(message: Message, state: FSMContext):
    """Video linklarni qabul qilish va kinoni saqlash"""
    links_text = message.text.strip()
    logger.info(f"[ADMIN] Video link keldi: {links_text[:50]}...")
    data = await state.get_data()
    
    try:
        # Kinoni bazaga qo'shish
        movie_id = await db.add_movie(
            name=data['movie_name'],
            code=data['movie_code'],
            movie_type=data['movie_type']
        )
        logger.info(f"[ADMIN] Kino bazaga qo'shildi, ID: {movie_id}")
        
        if not movie_id:
            await message.answer("❌ Kinoni saqlashda xato!")
            await state.clear()
            return
        
        # Video linklarni qayta ishlash
        # Oddiy kino uchun (default)
        success = await db.add_movie_link(movie_id, links_text, 1)
        logger.info(f"[ADMIN] Video link qo'shildi: {success}")
        
        if success:
            # Tekshirish uchun qayta o'qib ko'rish
            test_links = await db.get_movie_links(movie_id)
            logger.info(f"[ADMIN] Tekshirish: {len(test_links)} ta link topildi")
            
            await message.answer(
                f"✅ <b>{data['movie_name']}</b> kino muvaffaqiyatli qo'shildi!\n\n"
                f"🔢 Kod: <b>{data['movie_code']}</b>\n"
                f"📺 Tur: Kino\n"
                f"🔗 Linklar: {len(test_links)} ta",
                parse_mode="HTML"
            )
        else:
            await message.answer("❌ Video link qo'shishda xato!")
        
    except Exception as e:
        logger.error(f"Kino qo'shishda xato: {e}")
        await message.answer("❌ Kinoni saqlashda xato yuz berdi!")
    
    await state.clear()

@router.callback_query(F.data == "admin_channels")
async def admin_channels_callback(callback: CallbackQuery):
    """Kanallar boshqaruvi"""
    keyboard = create_admin_channels_keyboard()
    await callback.message.edit_text(
        "📺 <b>Kanallar boshqaruvi</b>\n\n"
        "Quyidagi tugmalardan birini tanlang:",
        reply_markup=keyboard,
        parse_mode="HTML"
    )
    try:
        await callback.answer()
    except Exception as e:
        logger.warning(f"Callback answer xatosi: {e}")
        pass

# Eski kino o'chirish funksiyasi olib tashlandi - endi "Kinolar ro'yxati" orqali o'chiriladi

@router.callback_query(F.data == "admin_add_channel")
async def admin_add_channel_callback(callback: CallbackQuery, state: FSMContext):
    """Kanal qo'shish jarayonini boshlash"""
    await callback.message.edit_text(
        "📺 <b>Yangi kanal qo'shish</b>\n\n"
        "Kanal ID'sini kiriting (masalan: -1001234567890):",
        reply_markup=create_cancel_keyboard(),
        parse_mode="HTML"
    )
    await state.set_state(AdminStates.waiting_channel_id)
    try:
        await callback.answer()
    except Exception as e:
        logger.warning(f"Callback answer xatosi: {e}")
        pass

@router.message(AdminStates.waiting_channel_id, F.text)
async def process_channel_id(message: Message, state: FSMContext):
    """Kanal ID'sini qabul qilish"""
    try:
        channel_id_text = message.text.strip()
        # Kanal ID'sini integer'ga o'tkazish (bazada BIGINT)
        channel_id = int(channel_id_text)
        await state.update_data(channel_id=channel_id)
        
        await message.answer(
            f"🆔 Kanal ID: <b>{channel_id}</b>\n\n"
            "Kanal nomini kiriting:",
            reply_markup=create_cancel_keyboard(),
            parse_mode="HTML"
        )
        await state.set_state(AdminStates.waiting_channel_title)
    except ValueError:
        await message.answer(
            "❌ Noto'g'ri format! Kanal ID raqam bo'lishi kerak.\n\n"
            "Masalan: -1001234567890",
            reply_markup=create_cancel_keyboard()
        )

@router.message(AdminStates.waiting_channel_title, F.text)
async def process_channel_title(message: Message, state: FSMContext):
    """Kanal nomini qabul qilish"""
    channel_title = message.text.strip()
    await state.update_data(channel_title=channel_title)
    
    await message.answer(
        f"📺 Kanal nomi: <b>{channel_title}</b>\n\n"
        "Kanal linkini kiriting (masalan: https://t.me/channel):",
        reply_markup=create_cancel_keyboard(),
        parse_mode="HTML"
    )
    await state.set_state(AdminStates.waiting_channel_url)

@router.message(AdminStates.waiting_channel_url, F.text)
async def process_channel_url(message: Message, state: FSMContext):
    """Kanal URL'ini qabul qilish va kanalni saqlash"""
    channel_url = message.text.strip()
    data = await state.get_data()
    
    try:
        logger.info(f"Kanal saqlanmoqda: ID={data['channel_id']}, title={data['channel_title']}, url={channel_url}")
        success = await db.add_channel(
            channel_id=data['channel_id'],
            title=data['channel_title'],
            url=channel_url
        )
        
        if success:
            await message.answer(
                f"✅ <b>{data['channel_title']}</b> kanali muvaffaqiyatli qo'shildi!\n\n"
                f"🆔 ID: <b>{data['channel_id']}</b>\n"
                f"🔗 Link: {channel_url}",
                parse_mode="HTML"
            )
        else:
            await message.answer("❌ Kanalni saqlashda xato!")
            
    except Exception as e:
        logger.error(f"Kanal qo'shishda xato: {e}")
        await message.answer("❌ Kanalni saqlashda xato yuz berdi!")
    
    await state.clear()

@router.callback_query(F.data == "admin_stats")
async def admin_stats_callback(callback: CallbackQuery):
    """Bot statistikasi"""
    try:
        stats = await db.get_bot_stats()
        top_movies = await db.get_top_movies(limit=10)
        
        stats_text = (
            "📊 <b>Bot Statistikasi</b>\n\n"
            f"👥 Jami foydalanuvchilar: <b>{stats['total_users']}</b>\n"
            f"🎬 Jami kinolar: <b>{stats['total_movies']}</b>\n"
            f"📺 Jami seriallar: <b>{stats['total_series']}</b>\n"
            f"📱 Faol kanallar: <b>{stats['active_channels']}</b>\n\n"
            f"🔥 <b>TOP kinolar:</b>\n"
        )
        if top_movies:
            for i, m in enumerate(top_movies, 1):
                stats_text += f"{i}. {m['name']} — {m.get('request_count',0)} so'rov\n"
        else:
            stats_text += "Hali so'rovlar yo'q."
        
        await callback.message.edit_text(
            stats_text,
            reply_markup=create_admin_main_keyboard(),
            parse_mode="HTML"
        )
    except Exception as e:
        logger.error(f"Statistika olishda xato: {e}")
        await callback.answer("❌ Statistika olishda xato!", show_alert=True)
    
    try:
        await callback.answer()
    except Exception as e:
        logger.warning(f"Callback answer xatosi: {e}")
        pass

@router.callback_query(F.data == "admin_list_channels")
async def admin_list_channels_callback(callback: CallbackQuery):
    """Kanallar ro'yxati"""
    try:
        channels = await db.get_all_channels()
        
        if not channels:
            await callback.message.edit_text(
                "📺 <b>Barcha kanallar</b>\n\n"
                "❌ Hech qanday kanal topilmadi.",
                reply_markup=create_admin_channels_keyboard(),
                parse_mode="HTML"
            )
        else:
            channels_text = "📺 <b>Kanallar:</b>\n\n"
            for i, channel in enumerate(channels, 1):
                channels_text += (
                    f"{i}. <b>{channel['channel_title']}</b>\n"
                    f"   🆔 ID: <code>{channel['channel_id']}</code>\n"
                    f"   🔗 Link: {channel.get('channel_url', 'N/A')} | Holat: {'faol' if channel.get('is_active') else 'nofaol'}\n\n"
                )
            
            await callback.message.edit_text(
                channels_text,
                reply_markup=create_admin_channels_keyboard(),
                parse_mode="HTML"
            )
    except Exception as e:
        logger.error(f"Kanallar ro'yxatini olishda xato: {e}")
        await callback.answer("❌ Kanallar ro'yxatini olishda xato!", show_alert=True)
    
    try:
        await callback.answer()
    except Exception as e:
        logger.warning(f"Callback answer xatosi: {e}")
        pass

@router.callback_query(F.data == "admin_delete_channel")
async def admin_delete_channel_callback(callback: CallbackQuery, state: FSMContext):
    """Kanal o'chirish bo'yicha yo'riqnoma"""
    channels = await db.get_all_channels()  # Barcha kanallarni olish (faol/nofaol)
    if not channels:
        await callback.message.edit_text(
            "❌ Hech qanday kanal topilmadi.",
            reply_markup=create_admin_channels_keyboard()
        )
        try:
            await callback.answer()
        except Exception as e:
            logger.warning(f"Callback answer xatosi: {e}")
            pass
        return
    text = "🗑 <b>Kanal o'chirish</b>\n\nQuyidagi kanallardan birining ID'sini yuboring:\n\n"
    for i, ch in enumerate(channels, 1):
        status = "faol" if ch.get('is_active') else "nofaol"
        text += (
            f"{i}. {ch['channel_title']}\n"
            f"   🆔 <code>{ch['channel_id']}</code>\n"
            f"   🔗 {ch.get('channel_url', 'N/A')}\n"
            f"   📊 Holat: {status}\n\n"
        )
    try:
        try:
            await callback.message.edit_text(text, reply_markup=create_admin_channels_keyboard(), parse_mode="HTML")
        except Exception as e:
            logger.warning(f"Message edit xatosi: {e}")
            pass
        pass
    except Exception as e:
        logger.warning(f"Message edit xatosi: {e}")
        pass
    # Holatga o'tkazish
    await state.set_state(AdminStates.waiting_channel_delete_id)
    try:
        await callback.answer()
    except Exception as e:
        logger.warning(f"Callback answer xatosi: {e}")
        pass

@router.message(AdminStates.waiting_channel_delete_id, F.text)
async def process_channel_delete_id(message: Message, state: FSMContext):
    """Yuborilgan ID bo'yicha kanalni o'chirish"""
    try:
        channel_id = int(message.text.strip())
    except ValueError:
        await message.answer("❌ Noto'g'ri format! Kanal ID raqam bo'lishi kerak.")
        return
    success = await db.remove_channel(channel_id)
    if success:
        await message.answer(f"✅ Kanal o'chirildi: <code>{channel_id}</code>", parse_mode="HTML")
    else:
        await message.answer("❌ Bunday ID'li kanal topilmadi yoki xato yuz berdi.")
    await state.clear()

@router.message(AdminStates.waiting_channel_activate_id, F.text)
async def process_channel_activate_id(message: Message, state: FSMContext):
    """Kanalni faol qilish"""
    try:
        channel_id = int(message.text.strip())
    except ValueError:
        await message.answer("❌ Noto'g'ri format! Kanal ID raqam bo'lishi kerak.")
        return
    
    success = await db.activate_channel(channel_id)
    if success:
        await message.answer(f"✅ Kanal faol qilindi: <code>{channel_id}</code>", parse_mode="HTML")
    else:
        await message.answer("❌ Bunday ID'li kanal topilmadi yoki xato yuz berdi.")
    await state.clear()

@router.message(AdminStates.waiting_channel_deactivate_id, F.text)
async def process_channel_deactivate_id(message: Message, state: FSMContext):
    """Kanalni nofaol qilish"""
    try:
        channel_id = int(message.text.strip())
    except ValueError:
        await message.answer("❌ Noto'g'ri format! Kanal ID raqam bo'lishi kerak.")
        return
    
    success = await db.deactivate_channel(channel_id)
    if success:
        await message.answer(f"✅ Kanal nofaol qilindi: <code>{channel_id}</code>", parse_mode="HTML")
    else:
        await message.answer("❌ Bunday ID'li kanal topilmadi yoki xato yuz berdi.")
    await state.clear()

@router.callback_query(F.data == "admin_activate_channel")
async def admin_activate_channel_callback(callback: CallbackQuery, state: FSMContext):
    """Kanalni faol qilish"""
    channels = await db.get_all_channels()
    inactive_channels = [ch for ch in channels if not ch.get('is_active')]
    
    if not inactive_channels:
        await callback.message.edit_text(
            "❌ Nofaol kanal topilmadi.",
            reply_markup=create_admin_channels_keyboard()
        )
        try:
            await callback.answer()
        except Exception as e:
            logger.warning(f"Callback answer xatosi: {e}")
            pass
        return
    
    text = "✅ <b>Kanalni faol qilish</b>\n\nQuyidagi nofaol kanallardan birining ID'sini yuboring:\n\n"
    for i, ch in enumerate(inactive_channels, 1):
        text += (
            f"{i}. {ch['channel_title']}\n"
            f"   🆔 <code>{ch['channel_id']}</code>\n"
            f"   🔗 {ch.get('channel_url', 'N/A')}\n\n"
        )
    
    try:
        await callback.message.edit_text(text, reply_markup=create_admin_channels_keyboard(), parse_mode="HTML")
    except Exception as e:
        logger.warning(f"Message edit xatosi: {e}")
        pass
    await state.set_state(AdminStates.waiting_channel_activate_id)
    try:
        await callback.answer()
    except Exception as e:
        logger.warning(f"Callback answer xatosi: {e}")
        pass

@router.callback_query(F.data == "admin_deactivate_channel")
async def admin_deactivate_channel_callback(callback: CallbackQuery, state: FSMContext):
    """Kanalni nofaol qilish"""
    channels = await db.get_active_channels()
    
    if not channels:
        await callback.message.edit_text(
            "❌ Faol kanal topilmadi.",
            reply_markup=create_admin_channels_keyboard()
        )
        try:
            await callback.answer()
        except Exception as e:
            logger.warning(f"Callback answer xatosi: {e}")
            pass
        return
    
    text = "❌ <b>Kanalni nofaol qilish</b>\n\nQuyidagi faol kanallardan birining ID'sini yuboring:\n\n"
    for i, ch in enumerate(channels, 1):
        text += (
            f"{i}. {ch['channel_title']}\n"
            f"   🆔 <code>{ch['channel_id']}</code>\n"
            f"   🔗 {ch.get('channel_url', 'N/A')}\n\n"
        )
    
    try:
        await callback.message.edit_text(text, reply_markup=create_admin_channels_keyboard(), parse_mode="HTML")
    except Exception as e:
        logger.warning(f"Message edit xatosi: {e}")
        pass
    await state.set_state(AdminStates.waiting_channel_deactivate_id)
    try:
        await callback.answer()
    except Exception as e:
        logger.warning(f"Callback answer xatosi: {e}")
        pass

@router.callback_query(F.data == "admin_users")
async def admin_users_callback(callback: CallbackQuery):
    """Foydalanuvchilar bo'yicha tezkor ma'lumot"""
    try:
        stats = await db.get_bot_stats()
        # So'nggi 10 foydalanuvchini chiqarish
        async with db.pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT user_id, username, first_name, search_count, last_active FROM users ORDER BY last_active DESC LIMIT 10"
            )
            users = [dict(r) for r in rows]
        text = (
            "👥 <b>Foydalanuvchilar</b>\n\n"
            f"Jami: <b>{stats['total_users']}</b> ta\n\n"
        )
        if users:
            text += "So'nggi 10 faol foydalanuvchi:\n\n"
            for i, u in enumerate(users, 1):
                uname = ("@" + u['username']) if u.get('username') else (u.get('first_name') or "Noma'lum")
                text += (
                    f"{i}. {uname} \n"
                    f"   ID: <code>{u['user_id']}</code> | Qidiruvlar: {u['search_count']}\n"
                )
        else:
            text += "Hozircha foydalanuvchilar ro'yxati bo'sh."
        await callback.message.edit_text(text, reply_markup=create_admin_main_keyboard(), parse_mode="HTML")
    except Exception:
        await callback.answer("❌ Ma'lumotlarni olishda xato!", show_alert=True)
    try:
        await callback.answer()
    except Exception as e:
        logger.warning(f"Callback answer xatosi: {e}")
        pass

@router.callback_query(F.data == "cancel")
async def cancel_callback(callback: CallbackQuery, state: FSMContext):
    """Jarayonni bekor qilish"""
    await state.clear()
    await callback.message.edit_text(
        "❌ Jarayon bekor qilindi.",
        reply_markup=create_admin_main_keyboard()
    )
    try:
        await callback.answer()
    except Exception as e:
        logger.warning(f"Callback answer xatosi: {e}")
        pass

@router.callback_query(F.data == "admin_close")
async def admin_close_callback(callback: CallbackQuery):
    """Admin panelni yopish"""
    await callback.message.delete()
    await callback.answer("Admin panel yopildi.")

# Admin qo'shimcha komandalar
@router.message(Command("addadmin"))
async def add_admin_command(message: Message):
    """Yangi admin qo'shish komandasi"""
    args = message.text.split()
    if len(args) < 2:
        await message.answer(
            "❌ Noto'g'ri format!\n\n"
            "To'g'ri format: /addadmin user_id\n"
            "Masalan: /addadmin 123456789"
        )
        return
    
    try:
        new_admin_id = int(args[1])
        success = await db.add_admin(new_admin_id)
        
        if success:
            await message.answer(f"✅ {new_admin_id} ID'li foydalanuvchi admin qilindi!")
        else:
            await message.answer("❌ Admin qo'shishda xato!")
    except ValueError:
        await message.answer("❌ User ID raqam bo'lishi kerak!")

@router.message(F.text == "📊 Statistika")
async def stats_command(message: Message):
    """Statistika ko'rsatish"""
    try:
        stats = await db.get_bot_stats()
        
        stats_text = (
            "📊 <b>Tezkor Statistika</b>\n\n"
            f"👥 Foydalanuvchilar: <b>{stats['total_users']}</b>\n"
            f"🎬 Kinolar: <b>{stats['total_movies']}</b>\n"
            f"📺 Seriallar: <b>{stats['total_series']}</b>\n"
            f"📱 Kanallar: <b>{stats['active_channels']}</b>"
        )
        
        await message.answer(stats_text, parse_mode="HTML")
    except Exception as e:
        logger.error(f"Statistika xatosi: {e}")
        await message.answer("❌ Statistika olishda xato!")