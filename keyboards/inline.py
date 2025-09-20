from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from typing import List, Dict

def create_subscription_keyboard(channels: List[Dict]) -> InlineKeyboardMarkup:
    """Majburiy obuna kanallari uchun keyboard"""
    buttons = []
    
    # Har bir kanal uchun tugma
    for channel in channels:
        if channel.get('channel_url'):
            buttons.append([
                InlineKeyboardButton(
                    text=f"📱 {channel['channel_title']}", 
                    url=channel['channel_url']
                )
            ])
    
    # Tekshirish tugmasi
    buttons.append([
        InlineKeyboardButton(
            text="✅ Obunani tekshirish", 
            callback_data="check_subscription"
        )
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def create_episodes_keyboard(episodes: List[Dict], page: int = 0) -> InlineKeyboardMarkup:
    """Serial qismlari uchun keyboard"""
    buttons = []
    
    # Har safar 10ta tugma ko'rsatish
    start_idx = page * 10
    end_idx = min(start_idx + 10, len(episodes))
    
    current_row = []
    for i in range(start_idx, end_idx):
        episode = episodes[i]
        current_row.append(
            InlineKeyboardButton(
                text=f"{episode['episode_number']}-qism",
                callback_data=f"episode_{episode['id']}"
            )
        )
        
        # Har 5 tugmadan keyin yangi qator
        if len(current_row) == 5:
            buttons.append(current_row)
            current_row = []
    
    # Qolgan tugmalar
    if current_row:
        buttons.append(current_row)
    
    # Sahifa tugmalari
    nav_buttons = []
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(text="⬅️ Orqaga", callback_data=f"episodes_page_{page-1}")
        )
    if end_idx < len(episodes):
        nav_buttons.append(
            InlineKeyboardButton(text="Keyingi ➡️", callback_data=f"episodes_page_{page+1}")
        )
    
    if nav_buttons:
        buttons.append(nav_buttons)
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def create_movie_results_keyboard(movies: List[Dict]) -> InlineKeyboardMarkup:
    """Qidiruv natijalari uchun keyboard"""
    buttons = []
    
    for movie in movies:
        similarity = movie.get('similarity', 0)
        movie_data = movie.get('movie', movie)
        
        button_text = f"🎬 {movie_data['name']}"
        if similarity > 0:
            button_text += f" ({similarity:.0f}%)"
            
        buttons.append([
            InlineKeyboardButton(
                text=button_text,
                callback_data=f"movie_{movie_data['code']}"
            )
        ])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def create_admin_main_keyboard() -> InlineKeyboardMarkup:
    """Admin asosiy menu keyboard"""
    buttons = [
        [
            InlineKeyboardButton(text="🎬 Kino qo'shish", callback_data="admin_add_movie"),
            InlineKeyboardButton(text="📋 Kinolar ro'yxati", callback_data="admin_list_movies")
        ],
        [
            InlineKeyboardButton(text="🗑 Kino o'chirish", callback_data="admin_delete_movie"),
            InlineKeyboardButton(text="📺 Kanallar", callback_data="admin_channels")
        ],
        [
            InlineKeyboardButton(text="👥 Foydalanuvchilar", callback_data="admin_users"),
            InlineKeyboardButton(text="📊 Statistika", callback_data="admin_stats")
        ],
        [
            InlineKeyboardButton(text="⚙️ Sozlamalar", callback_data="admin_settings"),
            InlineKeyboardButton(text="❌ Yopish", callback_data="admin_close")
        ]
    ]
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def create_admin_channels_keyboard() -> InlineKeyboardMarkup:
    """Admin kanal boshqaruv keyboard"""
    buttons = [
        [
            InlineKeyboardButton(text="➕ Kanal qo'shish", callback_data="admin_add_channel"),
            InlineKeyboardButton(text="🗑 Kanal o'chirish", callback_data="admin_delete_channel")
        ],
        [
            InlineKeyboardButton(text="✅ Kanal faol qilish", callback_data="admin_activate_channel"),
            InlineKeyboardButton(text="❌ Kanal nofaol qilish", callback_data="admin_deactivate_channel")
        ],
        [
            InlineKeyboardButton(text="📋 Kanallar ro'yxati", callback_data="admin_list_channels")
        ],
        [
            InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_main")
        ]
    ]
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def create_cancel_keyboard() -> InlineKeyboardMarkup:
    """Bekor qilish keyboard"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel")]
    ])

def create_admin_entry_inline_keyboard() -> InlineKeyboardMarkup:
    """Admin panelga kirish uchun bitta inline tugma"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👨‍💼 Admin panel", callback_data="admin_main")]
    ])
