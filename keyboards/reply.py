from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def create_admin_entry_keyboard() -> ReplyKeyboardMarkup:
    """Faqat adminlar uchun bitta kirish tugmasi"""
    buttons = [[KeyboardButton(text="👨‍💼 Admin panel")]]
    return ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True,
        one_time_keyboard=False
    )