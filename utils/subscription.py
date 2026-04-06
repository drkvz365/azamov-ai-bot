# ============================================================
#  A'zamov AI Bot — Subscription Checker
# ============================================================

import logging
from aiogram import Bot
from aiogram.exceptions import TelegramForbiddenError, TelegramBadRequest

logger = logging.getLogger(__name__)


async def check_subscriptions(bot: Bot, user_id: int,
                               channels: list[dict]) -> list[dict]:
    """
    Returns list of channels where user is NOT subscribed.
    channels = [{"channel_id": "@chan", "title": "...", "invite_link": "..."}]
    """
    not_subscribed = []
    for ch in channels:
        try:
            member = await bot.get_chat_member(ch["channel_id"], user_id)
            if member.status in ("left", "kicked", "restricted"):
                not_subscribed.append(ch)
        except (TelegramForbiddenError, TelegramBadRequest) as e:
            logger.warning(f"Can't check {ch['channel_id']}: {e}")
            # If bot can't check, skip silently
        except Exception as e:
            logger.error(f"Subscription check error for {ch['channel_id']}: {e}")
    return not_subscribed
