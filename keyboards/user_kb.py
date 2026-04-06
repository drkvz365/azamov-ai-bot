# ============================================================
#  A'zamov AI Bot — User Keyboards
# ============================================================

from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder


# ── Phone request ─────────────────────────────────────────────
def phone_keyboard() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardBuilder()
    kb.button(text="📱 Telefon raqamni yuborish", request_contact=True)
    kb.adjust(1)
    return kb.as_markup(resize_keyboard=True, one_time_keyboard=True)


# ── Main menu ─────────────────────────────────────────────────
def main_menu_keyboard() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardBuilder()
    kb.button(text="💬 Chat")
    kb.button(text="🔄 Tarixni tozalash")
    kb.button(text="ℹ️ Ma'lumot")
    kb.adjust(2, 1)
    return kb.as_markup(resize_keyboard=True)


# ── Subscription check ────────────────────────────────────────
def subscription_keyboard(channels: list[dict]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for ch in channels:
        link = ch.get("invite_link") or f"https://t.me/{ch['channel_id'].lstrip('@')}"
        builder.button(text=f"📢 {ch['title']}", url=link)
    builder.button(text="✅ Tekshirish", callback_data="check_sub")
    builder.adjust(1)
    return builder.as_markup()


# ── Back to main ──────────────────────────────────────────────
def back_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🏠 Asosiy menyu", callback_data="main_menu")
    return builder.as_markup()
