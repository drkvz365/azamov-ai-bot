#!/usr/bin/env python3
# ============================================================
#  A'zamov AI Bot — Main Entry Point
# ============================================================

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN, BOT_NAME, BOT_VERSION
from database import db
from utils.logger import setup_logging
from utils.ai_client import ai_client

# Handlers
from handlers.start import router as start_router
from handlers.chat import router as chat_router
from admin_panel import router as admin_router

logger = logging.getLogger(__name__)


async def on_startup(bot: Bot):
    """Called when bot starts."""
    await db.connect()
    me = await bot.get_me()
    logger.info(f"✅ {BOT_NAME} v{BOT_VERSION} started as @{me.username}")
    # Notify admins
    from config import ADMIN_IDS
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(
                admin_id,
                f"🚀 <b>{BOT_NAME}</b> ishga tushdi!\n"
                f"Versiya: {BOT_VERSION}",
                parse_mode="HTML",
            )
        except Exception:
            pass


async def on_shutdown(bot: Bot):
    """Called when bot shuts down."""
    await ai_client.close()
    await db.close()
    logger.info("Bot stopped.")


async def main():
    setup_logging()

    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )

    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    # Register routers (order matters!)
    dp.include_router(admin_router)   # Admin first
    dp.include_router(start_router)
    dp.include_router(chat_router)

    # Lifecycle hooks
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    logger.info(f"Starting {BOT_NAME}...")
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())


if __name__ == "__main__":
    asyncio.run(main())
