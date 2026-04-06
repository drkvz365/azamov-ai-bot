# ============================================================
#  A'zamov AI Bot — Database Layer (SQLite + aiosqlite)
# ============================================================

import aiosqlite
import asyncio
import logging
from datetime import datetime, date
from typing import Optional
from config import DATABASE_PATH
import os

logger = logging.getLogger(__name__)

# ── Ensure data directory exists ─────────────────────────────
os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)


# ── Schema ────────────────────────────────────────────────────
SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id         INTEGER PRIMARY KEY,
    full_name       TEXT    NOT NULL,
    username        TEXT,
    phone_number    TEXT,
    join_date       TEXT    NOT NULL,
    is_active       INTEGER DEFAULT 1,
    is_banned       INTEGER DEFAULT 0,
    message_count   INTEGER DEFAULT 0,
    last_active     TEXT
);

CREATE TABLE IF NOT EXISTS channels (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    channel_id  TEXT    NOT NULL UNIQUE,
    title       TEXT    NOT NULL,
    invite_link TEXT,
    added_by    INTEGER,
    added_at    TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS messages (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL,
    role        TEXT    NOT NULL,
    content     TEXT    NOT NULL,
    created_at  TEXT    NOT NULL,
    FOREIGN KEY(user_id) REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS daily_stats (
    stat_date       TEXT    PRIMARY KEY,
    new_users       INTEGER DEFAULT 0,
    active_users    INTEGER DEFAULT 0,
    total_messages  INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS broadcasts (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    admin_id    INTEGER NOT NULL,
    message     TEXT    NOT NULL,
    sent_count  INTEGER DEFAULT 0,
    fail_count  INTEGER DEFAULT 0,
    created_at  TEXT    NOT NULL
);
"""


class Database:
    def __init__(self):
        self._db: Optional[aiosqlite.Connection] = None

    async def connect(self):
        self._db = await aiosqlite.connect(DATABASE_PATH)
        self._db.row_factory = aiosqlite.Row
        await self._db.executescript(SCHEMA)
        await self._db.commit()
        logger.info("Database connected ✅")

    async def close(self):
        if self._db:
            await self._db.close()

    # ── Users ─────────────────────────────────────────────────

    async def get_user(self, user_id: int) -> Optional[dict]:
        async with self._db.execute(
            "SELECT * FROM users WHERE user_id = ?", (user_id,)
        ) as cur:
            row = await cur.fetchone()
            return dict(row) if row else None

    async def create_user(self, user_id: int, full_name: str,
                          username: Optional[str] = None,
                          phone_number: Optional[str] = None) -> bool:
        try:
            now = datetime.now().isoformat()
            await self._db.execute(
                """INSERT OR IGNORE INTO users
                   (user_id, full_name, username, phone_number, join_date, last_active)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (user_id, full_name, username, phone_number, now, now)
            )
            await self._db.commit()
            await self._update_daily_stats(new_user=True)
            return True
        except Exception as e:
            logger.error(f"create_user error: {e}")
            return False

    async def update_phone(self, user_id: int, phone: str):
        await self._db.execute(
            "UPDATE users SET phone_number = ? WHERE user_id = ?", (phone, user_id)
        )
        await self._db.commit()

    async def update_activity(self, user_id: int):
        now = datetime.now().isoformat()
        today = date.today().isoformat()
        await self._db.execute(
            """UPDATE users
               SET last_active = ?, message_count = message_count + 1
               WHERE user_id = ?""",
            (now, user_id)
        )
        await self._db.commit()
        # daily active tracking
        await self._db.execute(
            """INSERT INTO daily_stats (stat_date, active_users, total_messages)
               VALUES (?, 1, 1)
               ON CONFLICT(stat_date) DO UPDATE
               SET total_messages = total_messages + 1""",
            (today,)
        )
        await self._db.commit()

    async def ban_user(self, user_id: int, banned: bool = True):
        await self._db.execute(
            "UPDATE users SET is_banned = ? WHERE user_id = ?",
            (1 if banned else 0, user_id)
        )
        await self._db.commit()

    async def is_banned(self, user_id: int) -> bool:
        user = await self.get_user(user_id)
        return bool(user and user["is_banned"])

    async def get_all_users(self) -> list[dict]:
        async with self._db.execute(
            "SELECT * FROM users WHERE is_banned = 0 ORDER BY join_date DESC"
        ) as cur:
            rows = await cur.fetchall()
            return [dict(r) for r in rows]

    async def get_users_count(self) -> int:
        async with self._db.execute(
            "SELECT COUNT(*) as cnt FROM users WHERE is_banned = 0"
        ) as cur:
            row = await cur.fetchone()
            return row["cnt"]

    async def get_active_users_today(self) -> int:
        today = date.today().isoformat()
        async with self._db.execute(
            """SELECT COUNT(*) as cnt FROM users
               WHERE DATE(last_active) = ? AND is_banned = 0""",
            (today,)
        ) as cur:
            row = await cur.fetchone()
            return row["cnt"]

    # ── Channels ──────────────────────────────────────────────

    async def add_channel(self, channel_id: str, title: str,
                          invite_link: str = None, admin_id: int = None):
        now = datetime.now().isoformat()
        await self._db.execute(
            """INSERT OR REPLACE INTO channels
               (channel_id, title, invite_link, added_by, added_at)
               VALUES (?, ?, ?, ?, ?)""",
            (channel_id, title, invite_link, admin_id, now)
        )
        await self._db.commit()

    async def remove_channel(self, channel_id: str):
        await self._db.execute(
            "DELETE FROM channels WHERE channel_id = ?", (channel_id,)
        )
        await self._db.commit()

    async def get_channels(self) -> list[dict]:
        async with self._db.execute("SELECT * FROM channels") as cur:
            rows = await cur.fetchall()
            return [dict(r) for r in rows]

    # ── Conversation History ──────────────────────────────────

    async def save_message(self, user_id: int, role: str, content: str):
        now = datetime.now().isoformat()
        await self._db.execute(
            "INSERT INTO messages (user_id, role, content, created_at) VALUES (?, ?, ?, ?)",
            (user_id, role, content, now)
        )
        await self._db.commit()

    async def get_history(self, user_id: int, limit: int = 20) -> list[dict]:
        async with self._db.execute(
            """SELECT role, content FROM messages
               WHERE user_id = ?
               ORDER BY id DESC LIMIT ?""",
            (user_id, limit)
        ) as cur:
            rows = await cur.fetchall()
            return list(reversed([dict(r) for r in rows]))

    async def clear_history(self, user_id: int):
        await self._db.execute(
            "DELETE FROM messages WHERE user_id = ?", (user_id,)
        )
        await self._db.commit()

    # ── Stats ─────────────────────────────────────────────────

    async def get_stats(self) -> dict:
        total = await self.get_users_count()
        active_today = await self.get_active_users_today()

        async with self._db.execute(
            "SELECT SUM(message_count) as total_msgs FROM users"
        ) as cur:
            row = await cur.fetchone()
            total_msgs = row["total_msgs"] or 0

        today = date.today().isoformat()
        async with self._db.execute(
            "SELECT new_users FROM daily_stats WHERE stat_date = ?", (today,)
        ) as cur:
            row = await cur.fetchone()
            new_today = row["new_users"] if row else 0

        return {
            "total_users": total,
            "active_today": active_today,
            "total_messages": total_msgs,
            "new_today": new_today,
        }

    # ── Broadcasts ────────────────────────────────────────────

    async def save_broadcast(self, admin_id: int, message: str,
                             sent: int, fail: int):
        now = datetime.now().isoformat()
        await self._db.execute(
            """INSERT INTO broadcasts
               (admin_id, message, sent_count, fail_count, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (admin_id, message, sent, fail, now)
        )
        await self._db.commit()

    # ── Private helpers ───────────────────────────────────────

    async def _update_daily_stats(self, new_user: bool = False):
        today = date.today().isoformat()
        if new_user:
            await self._db.execute(
                """INSERT INTO daily_stats (stat_date, new_users)
                   VALUES (?, 1)
                   ON CONFLICT(stat_date) DO UPDATE
                   SET new_users = new_users + 1""",
                (today,)
            )
            await self._db.commit()


# Singleton
db = Database()
