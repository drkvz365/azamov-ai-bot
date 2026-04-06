# ============================================================
#  A'zamov AI Bot — Admin Keyboards
# ============================================================

from aiogram.types import InlineKeyboardMarkup, ReplyKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder


def admin_panel_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="📊 Statistika",       callback_data="admin_stats")
    builder.button(text="👥 Foydalanuvchilar", callback_data="admin_users")
    builder.button(text="📢 Kanal qo'shish",   callback_data="admin_add_channel")
    builder.button(text="🗑 Kanal o'chirish",  callback_data="admin_del_channel")
    builder.button(text="📨 Broadcast",        callback_data="admin_broadcast")
    builder.button(text="✉️ DM yuborish",      callback_data="admin_dm")
    builder.button(text="📋 Kanallar ro'yxati", callback_data="admin_list_channels")
    builder.button(text="🔄 Yangilash",        callback_data="admin_refresh")
    builder.adjust(2)
    return builder.as_markup()


def admin_back_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="◀️ Admin panel", callback_data="admin_panel")
    return builder.as_markup()


def channel_list_keyboard(channels: list[dict]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for ch in channels:
        builder.button(
            text=f"❌ {ch['title']}",
            callback_data=f"admin_remove_ch:{ch['channel_id']}"
        )
    builder.button(text="◀️ Orqaga", callback_data="admin_panel")
    builder.adjust(1)
    return builder.as_markup()


def confirm_broadcast_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Ha, yuborish", callback_data="confirm_broadcast")
    builder.button(text="❌ Bekor qilish", callback_data="admin_panel")
    builder.adjust(2)
    return builder.as_markup()
