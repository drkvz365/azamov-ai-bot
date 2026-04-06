# ============================================================
#  A'zamov AI Bot — Start & Registration Handlers
# ============================================================

import asyncio
import logging
from aiogram import Router, F, Bot
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database import db
from keyboards import (
    phone_keyboard, main_menu_keyboard,
    subscription_keyboard, back_keyboard,
)
from utils.subscription import check_subscriptions
from config import BOT_NAME

logger = logging.getLogger(__name__)
router = Router()


class Registration(StatesGroup):
    waiting_phone = State()


# ── Helpers ───────────────────────────────────────────────────

async def _send_welcome_animation(message: Message):
    """Animated welcome — sends a few messages with delays."""
    m = await message.answer("🤖")
    await asyncio.sleep(0.4)
    await m.edit_text("🤖 Yuklanmoqda...")
    await asyncio.sleep(0.5)
    await m.edit_text(f"✨ {BOT_NAME} ga xush kelibsiz!")


async def _check_and_prompt_subscription(message: Message, bot: Bot,
                                          user_id: int) -> bool:
    """Returns True if user passes all subscription checks."""
    channels = await db.get_channels()
    if not channels:
        return True
    missing = await check_subscriptions(bot, user_id, channels)
    if missing:
        kb = subscription_keyboard(missing)
        await message.answer(
            "📢 <b>Botdan foydalanish uchun quyidagi kanallarga obuna bo'ling:</b>\n\n"
            + "\n".join(f"• {ch['title']}" for ch in missing),
            parse_mode="HTML",
            reply_markup=kb,
        )
        return False
    return True


# ── /start ────────────────────────────────────────────────────

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, bot: Bot):
    user = message.from_user
    existing = await db.get_user(user.id)

    if existing:
        # Already registered
        if await db.is_banned(user.id):
            await message.answer("⛔ Siz bloklangansiz.")
            return
        subscribed = await _check_and_prompt_subscription(message, bot, user.id)
        if subscribed:
            await message.answer(
                f"👋 Qaytib keldingiz, <b>{user.first_name}</b>!\n"
                f"💬 Menga istalgan savol bering.",
                parse_mode="HTML",
                reply_markup=main_menu_keyboard(),
            )
        return

    # New user — start registration
    await _send_welcome_animation(message)
    await asyncio.sleep(0.3)
    await message.answer(
        f"👋 Assalomu alaykum, <b>{user.first_name}</b>!\n\n"
        f"Men <b>{BOT_NAME}</b> — sizning aqlli yordamchingizman.\n\n"
        f"📱 Davom etish uchun telefon raqamingizni yuboring:",
        parse_mode="HTML",
        reply_markup=phone_keyboard(),
    )
    await state.set_state(Registration.waiting_phone)


# ── Phone contact ─────────────────────────────────────────────

@router.message(Registration.waiting_phone, F.contact)
async def handle_contact(message: Message, state: FSMContext, bot: Bot):
    contact = message.contact
    user = message.from_user

    # Security: ensure contact belongs to this user
    if contact.user_id != user.id:
        await message.answer("⚠️ Iltimos, o'zingizning raqamingizni yuboring.")
        return

    phone = contact.phone_number
    await db.create_user(
        user_id=user.id,
        full_name=user.full_name or user.first_name,
        username=user.username,
        phone_number=phone,
    )
    await state.clear()

    # Check subscriptions
    subscribed = await _check_and_prompt_subscription(message, bot, user.id)
    if not subscribed:
        return

    await message.answer(
        f"✅ <b>Ro'yxatdan o'tdingiz!</b>\n\n"
        f"🎉 Endi {BOT_NAME} dan to'liq foydalanishingiz mumkin.\n\n"
        f"💬 Menga istalgan savol bering — men har doim tayyorman!",
        parse_mode="HTML",
        reply_markup=main_menu_keyboard(),
    )


@router.message(Registration.waiting_phone)
async def handle_phone_text(message: Message):
    await message.answer(
        "📱 Iltimos, tugmani bosib telefon raqamingizni yuboring.",
        reply_markup=phone_keyboard(),
    )


# ── Subscription callback ──────────────────────────────────────

@router.callback_query(F.data == "check_sub")
async def check_sub_callback(callback: CallbackQuery, bot: Bot):
    user_id = callback.from_user.id

    if await db.is_banned(user_id):
        await callback.answer("⛔ Bloklangansiz.", show_alert=True)
        return

    channels = await db.get_channels()
    missing = await check_subscriptions(bot, user_id, channels)

    if missing:
        await callback.answer(
            "❌ Hali obuna bo'lmagan kanallar bor!", show_alert=True
        )
        # Update keyboard
        kb = subscription_keyboard(missing)
        try:
            await callback.message.edit_reply_markup(reply_markup=kb)
        except Exception:
            pass
    else:
        await callback.answer("✅ Rahmat! Obunalar tekshirildi.", show_alert=True)
        await callback.message.delete()
        await callback.message.answer(
            f"🎉 Ajoyib! Endi {BOT_NAME} dan foydalanishingiz mumkin.\n"
            f"💬 Menga istalgan savol bering!",
            reply_markup=main_menu_keyboard(),
        )


# ── /help ─────────────────────────────────────────────────────

@router.message(Command("help"))
async def cmd_help(message: Message):
    text = (
        f"<b>🤖 {BOT_NAME} — Qo'llanma</b>\n\n"
        "💬 Menga istalgan savolingizni yozing\n"
        "🔄 /clear — Suhbat tarixini tozalash\n"
        "ℹ️ /info — Bot haqida ma'lumot\n\n"
        "<i>Har qanday mavzuda yordam bera olaman: fan, texnologiya, "
        "til, biznes, dasturlash va boshqalar.</i>"
    )
    await message.answer(text, parse_mode="HTML")


# ── /info ─────────────────────────────────────────────────────

@router.message(Command("info"))
@router.message(F.text == "ℹ️ Ma'lumot")
async def cmd_info(message: Message):
    from config import BOT_VERSION
    text = (
        f"<b>🤖 {BOT_NAME}</b>\n"
        f"<b>Versiya:</b> {BOT_VERSION}\n\n"
        "Men sun'iy intellekt asosidagi yordamchiman.\n"
        "Azamov jamoasi tomonidan yaratilganman.\n\n"
        "📌 <b>Imkoniyatlarim:</b>\n"
        "• Har qanday savollarga javob berish\n"
        "• O'zbek va boshqa tillarda muloqot\n"
        "• Dasturlash, matematika, fan sohalari\n"
        "• Ijodiy yozish, tarjima\n"
        "• Va yana ko'p narsalar!"
    )
    await message.answer(text, parse_mode="HTML", reply_markup=back_keyboard())
