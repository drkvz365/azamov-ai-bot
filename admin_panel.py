# ============================================================
#  A'zamov AI Bot — Admin Panel
# ============================================================

import asyncio
import logging
from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database import db
from keyboards.admin_kb import (
    admin_panel_keyboard, admin_back_keyboard,
    channel_list_keyboard, confirm_broadcast_keyboard,
)
from config import ADMIN_IDS, BOT_NAME

logger = logging.getLogger(__name__)
router = Router()


# ── Admin filter ──────────────────────────────────────────────

def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


# ── FSM States ────────────────────────────────────────────────

class AdminStates(StatesGroup):
    adding_channel   = State()
    broadcast_text   = State()
    broadcast_confirm = State()
    dm_user_id       = State()
    dm_message       = State()


# ── /admin ────────────────────────────────────────────────────

@router.message(Command("admin"))
async def cmd_admin(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("⛔ Ruxsat yo'q.")
        return
    stats = await db.get_stats()
    text = (
        f"<b>🛡 {BOT_NAME} — Admin Panel</b>\n\n"
        f"👥 Jami foydalanuvchilar: <b>{stats['total_users']}</b>\n"
        f"📅 Bugun yangi: <b>{stats['new_today']}</b>\n"
        f"🟢 Bugun faol: <b>{stats['active_today']}</b>\n"
        f"💬 Jami xabarlar: <b>{stats['total_messages']}</b>"
    )
    await message.answer(text, parse_mode="HTML",
                         reply_markup=admin_panel_keyboard())


# ── Admin panel refresh ───────────────────────────────────────

@router.callback_query(F.data.in_({"admin_panel", "admin_refresh"}))
async def cb_admin_panel(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo'q.", show_alert=True)
        return
    stats = await db.get_stats()
    text = (
        f"<b>🛡 {BOT_NAME} — Admin Panel</b>\n\n"
        f"👥 Jami foydalanuvchilar: <b>{stats['total_users']}</b>\n"
        f"📅 Bugun yangi: <b>{stats['new_today']}</b>\n"
        f"🟢 Bugun faol: <b>{stats['active_today']}</b>\n"
        f"💬 Jami xabarlar: <b>{stats['total_messages']}</b>"
    )
    try:
        await callback.message.edit_text(
            text, parse_mode="HTML", reply_markup=admin_panel_keyboard()
        )
    except Exception:
        await callback.message.answer(
            text, parse_mode="HTML", reply_markup=admin_panel_keyboard()
        )
    await callback.answer()


# ── Statistics ────────────────────────────────────────────────

@router.callback_query(F.data == "admin_stats")
async def cb_stats(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔", show_alert=True)
        return
    stats = await db.get_stats()
    text = (
        f"<b>📊 Batafsil statistika</b>\n\n"
        f"👥 Jami foydalanuvchilar: <b>{stats['total_users']}</b>\n"
        f"🆕 Bugun yangi: <b>{stats['new_today']}</b>\n"
        f"🟢 Bugun faol: <b>{stats['active_today']}</b>\n"
        f"💬 Jami xabarlar: <b>{stats['total_messages']}</b>\n"
    )
    await callback.message.edit_text(
        text, parse_mode="HTML", reply_markup=admin_back_keyboard()
    )
    await callback.answer()


# ── User list ─────────────────────────────────────────────────

@router.callback_query(F.data == "admin_users")
async def cb_users(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔", show_alert=True)
        return
    users = await db.get_all_users()
    lines = []
    for u in users[:50]:   # show last 50
        name = u["full_name"]
        uid = u["user_id"]
        uname = f"@{u['username']}" if u["username"] else "—"
        msgs = u["message_count"]
        lines.append(f"• <b>{name}</b> ({uname}) | ID: <code>{uid}</code> | 💬{msgs}")

    text = (
        f"<b>👥 Foydalanuvchilar ({len(users)} ta)</b>\n"
        f"<i>(oxirgi 50 ta ko'rsatilmoqda)</i>\n\n" +
        "\n".join(lines) if lines else "Bo'sh"
    )
    # Split if needed
    if len(text) > 4000:
        text = text[:4000] + "\n..."
    await callback.message.edit_text(
        text, parse_mode="HTML", reply_markup=admin_back_keyboard()
    )
    await callback.answer()


# ── Add channel ───────────────────────────────────────────────

@router.callback_query(F.data == "admin_add_channel")
async def cb_add_channel(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔", show_alert=True)
        return
    await callback.message.edit_text(
        "📢 <b>Kanal qo'shish</b>\n\n"
        "Kanal ma'lumotlarini quyidagi formatda yuboring:\n"
        "<code>@username|Kanal nomi|https://invite.link</code>\n\n"
        "Misol: <code>@mychannel|Mening kanalim|https://t.me/mychannel</code>\n\n"
        "Bekor qilish: /cancel",
        parse_mode="HTML",
        reply_markup=admin_back_keyboard(),
    )
    await state.set_state(AdminStates.adding_channel)
    await callback.answer()


@router.message(AdminStates.adding_channel)
async def process_add_channel(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=admin_panel_keyboard())
        return

    parts = [p.strip() for p in message.text.split("|")]
    if len(parts) < 2:
        await message.answer(
            "⚠️ Format noto'g'ri!\n"
            "To'g'ri format: <code>@username|Kanal nomi|link(ixtiyoriy)</code>",
            parse_mode="HTML",
        )
        return

    channel_id = parts[0]
    title = parts[1]
    invite_link = parts[2] if len(parts) > 2 else None

    await db.add_channel(channel_id, title, invite_link, message.from_user.id)
    await state.clear()
    await message.answer(
        f"✅ Kanal qo'shildi: <b>{title}</b> ({channel_id})",
        parse_mode="HTML",
        reply_markup=admin_panel_keyboard(),
    )


# ── List / Remove channels ────────────────────────────────────

@router.callback_query(F.data == "admin_list_channels")
async def cb_list_channels(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔", show_alert=True)
        return
    channels = await db.get_channels()
    if not channels:
        await callback.answer("Hech qanday kanal yo'q.", show_alert=True)
        return
    text = "<b>📋 Majburiy kanallar:</b>\n\n" + "\n".join(
        f"• {ch['title']} — <code>{ch['channel_id']}</code>" for ch in channels
    )
    await callback.message.edit_text(
        text, parse_mode="HTML",
        reply_markup=channel_list_keyboard(channels),
    )
    await callback.answer()


@router.callback_query(F.data == "admin_del_channel")
async def cb_del_channel_menu(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔", show_alert=True)
        return
    channels = await db.get_channels()
    if not channels:
        await callback.answer("O'chirish uchun kanal yo'q.", show_alert=True)
        return
    await callback.message.edit_text(
        "🗑 <b>O'chirish uchun kanalni tanlang:</b>",
        parse_mode="HTML",
        reply_markup=channel_list_keyboard(channels),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin_remove_ch:"))
async def cb_remove_channel(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔", show_alert=True)
        return
    channel_id = callback.data.split(":", 1)[1]
    await db.remove_channel(channel_id)
    await callback.answer(f"✅ {channel_id} o'chirildi.", show_alert=True)
    # Refresh list
    channels = await db.get_channels()
    if channels:
        await callback.message.edit_reply_markup(
            reply_markup=channel_list_keyboard(channels)
        )
    else:
        await callback.message.edit_text(
            "✅ Barcha kanallar o'chirildi.",
            reply_markup=admin_back_keyboard(),
        )


# ── Broadcast ─────────────────────────────────────────────────

@router.callback_query(F.data == "admin_broadcast")
async def cb_broadcast(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔", show_alert=True)
        return
    await callback.message.edit_text(
        "📨 <b>Broadcast xabar</b>\n\n"
        "Barcha foydalanuvchilarga yuboriladigan xabarni yozing.\n"
        "Bekor qilish: /cancel",
        parse_mode="HTML",
        reply_markup=admin_back_keyboard(),
    )
    await state.set_state(AdminStates.broadcast_text)
    await callback.answer()


@router.message(AdminStates.broadcast_text)
async def process_broadcast_text(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=admin_panel_keyboard())
        return
    await state.update_data(broadcast_text=message.text)
    await message.answer(
        f"📋 <b>Preview:</b>\n\n{message.text}\n\n"
        f"Barcha foydalanuvchilarga yuborishni tasdiqlaysizmi?",
        parse_mode="HTML",
        reply_markup=confirm_broadcast_keyboard(),
    )
    await state.set_state(AdminStates.broadcast_confirm)


@router.callback_query(F.data == "confirm_broadcast", AdminStates.broadcast_confirm)
async def confirm_broadcast(callback: CallbackQuery, state: FSMContext, bot: Bot):
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔", show_alert=True)
        return
    data = await state.get_data()
    text = data.get("broadcast_text", "")
    await state.clear()

    users = await db.get_all_users()
    await callback.message.edit_text(f"⏳ Yuborilmoqda... (0/{len(users)})")

    sent, failed = 0, 0
    for i, user in enumerate(users):
        try:
            await bot.send_message(user["user_id"], text, parse_mode="HTML")
            sent += 1
        except Exception:
            failed += 1
        if (i + 1) % 30 == 0:
            await asyncio.sleep(1)
            try:
                await callback.message.edit_text(
                    f"⏳ Yuborilmoqda... ({i+1}/{len(users)})"
                )
            except Exception:
                pass

    await db.save_broadcast(callback.from_user.id, text, sent, failed)
    await callback.message.edit_text(
        f"✅ <b>Broadcast yakunlandi!</b>\n\n"
        f"📤 Yuborildi: <b>{sent}</b>\n"
        f"❌ Xato: <b>{failed}</b>",
        parse_mode="HTML",
        reply_markup=admin_back_keyboard(),
    )


# ── DM to specific user ───────────────────────────────────────

@router.callback_query(F.data == "admin_dm")
async def cb_dm(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔", show_alert=True)
        return
    await callback.message.edit_text(
        "✉️ <b>Foydalanuvchiga xabar</b>\n\n"
        "Foydalanuvchi ID sini yuboring:",
        parse_mode="HTML",
        reply_markup=admin_back_keyboard(),
    )
    await state.set_state(AdminStates.dm_user_id)
    await callback.answer()


@router.message(AdminStates.dm_user_id)
async def process_dm_user_id(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌", reply_markup=admin_panel_keyboard())
        return
    try:
        uid = int(message.text.strip())
        user = await db.get_user(uid)
        if not user:
            await message.answer("⚠️ Foydalanuvchi topilmadi.")
            return
        await state.update_data(dm_user_id=uid, dm_user_name=user["full_name"])
        await message.answer(
            f"✅ Foydalanuvchi: <b>{user['full_name']}</b>\n\n"
            f"Xabarni yozing:",
            parse_mode="HTML",
        )
        await state.set_state(AdminStates.dm_message)
    except ValueError:
        await message.answer("⚠️ Noto'g'ri ID. Raqam kiriting.")


@router.message(AdminStates.dm_message)
async def process_dm_message(message: Message, state: FSMContext, bot: Bot):
    if not is_admin(message.from_user.id):
        return
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌", reply_markup=admin_panel_keyboard())
        return
    data = await state.get_data()
    uid = data["dm_user_id"]
    name = data["dm_user_name"]
    await state.clear()
    try:
        await bot.send_message(
            uid,
            f"📩 <b>Admin xabari:</b>\n\n{message.text}",
            parse_mode="HTML",
        )
        await message.answer(
            f"✅ Xabar <b>{name}</b> ga yuborildi.",
            parse_mode="HTML",
            reply_markup=admin_panel_keyboard(),
        )
    except Exception as e:
        await message.answer(
            f"❌ Xabar yuborib bo'lmadi: {e}",
            reply_markup=admin_panel_keyboard(),
        )
