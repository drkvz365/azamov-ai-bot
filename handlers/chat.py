# ============================================================
#  A'zamov AI Bot — Chat Handler (core AI interaction)
# ============================================================

import asyncio
import logging
from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.enums import ChatAction

from database import db
from utils.ai_client import ai_client
from utils.rate_limiter import rate_limiter
from utils.subscription import check_subscriptions
from keyboards import main_menu_keyboard, subscription_keyboard
from config import MAX_HISTORY_MESSAGES

logger = logging.getLogger(__name__)
router = Router()


# ── Guards ────────────────────────────────────────────────────

async def _guard(message: Message, bot: Bot) -> bool:
    """
    Returns True if user can proceed.
    Checks: registered, not banned, subscribed, not rate-limited.
    """
    user_id = message.from_user.id

    # Check registered
    user = await db.get_user(user_id)
    if not user:
        await message.answer(
            "⚠️ Botdan foydalanish uchun /start buyrug'ini bosing."
        )
        return False

    # Check banned
    if user["is_banned"]:
        await message.answer("⛔ Siz bloklangansiz. Admin bilan bog'laning.")
        return False

    # Check subscriptions
    channels = await db.get_channels()
    if channels:
        missing = await check_subscriptions(bot, user_id, channels)
        if missing:
            kb = subscription_keyboard(missing)
            await message.answer(
                "📢 <b>Botdan foydalanish uchun avval kanallarga obuna bo'ling:</b>",
                parse_mode="HTML",
                reply_markup=kb,
            )
            return False

    # Rate limit
    allowed, wait = rate_limiter.is_allowed(user_id)
    if not allowed:
        await message.answer(
            f"⏳ Siz juda tez yubormoqdasiz!\n"
            f"Iltimos, <b>{wait}</b> soniya kuting.",
            parse_mode="HTML",
        )
        return False

    return True


# ── Main chat message ─────────────────────────────────────────

@router.message(F.text & ~F.text.startswith("/"))
async def handle_message(message: Message, bot: Bot):
    user_id = message.from_user.id
    text = message.text.strip()

    # Menu shortcuts
    if text == "💬 Chat":
        await message.answer(
            "💬 Menga savolingizni yozing!", reply_markup=main_menu_keyboard()
        )
        return
    if text == "🔄 Tarixni tozalash":
        await _clear_history(message)
        return

    if not await _guard(message, bot):
        return

    # Show typing indicator
    await bot.send_chat_action(message.chat.id, ChatAction.TYPING)

    # Get conversation history
    history = await db.get_history(user_id, limit=MAX_HISTORY_MESSAGES)

    # Send to AI
    typing_task = asyncio.create_task(
        _keep_typing(bot, message.chat.id)
    )
    try:
        response = await ai_client.chat(history, text)
    finally:
        typing_task.cancel()

    # Save to DB
    await db.save_message(user_id, "user", text)
    await db.save_message(user_id, "assistant", response)
    await db.update_activity(user_id)

    # Send response (split if too long)
    if len(response) > 4096:
        chunks = [response[i:i+4096] for i in range(0, len(response), 4096)]
        for chunk in chunks:
            await message.answer(chunk, parse_mode="HTML")
            await asyncio.sleep(0.1)
    else:
        await message.answer(response, parse_mode="HTML")


async def _keep_typing(bot: Bot, chat_id: int):
    """Keep sending typing action every 4 seconds until cancelled."""
    try:
        while True:
            await bot.send_chat_action(chat_id, ChatAction.TYPING)
            await asyncio.sleep(4)
    except asyncio.CancelledError:
        pass


# ── /clear ────────────────────────────────────────────────────

@router.message(Command("clear"))
@router.message(F.text == "🔄 Tarixni tozalash")
async def _clear_history(message: Message):
    await db.clear_history(message.from_user.id)
    await message.answer(
        "🔄 <b>Suhbat tarixi tozalandi!</b>\n"
        "Yangi suhbatni boshlashingiz mumkin.",
        parse_mode="HTML",
        reply_markup=main_menu_keyboard(),
    )


# ── Callback: main_menu ───────────────────────────────────────

@router.callback_query(F.data == "main_menu")
async def cb_main_menu(callback: CallbackQuery):
    await callback.message.answer(
        "🏠 Asosiy menyu", reply_markup=main_menu_keyboard()
    )
    await callback.answer()
