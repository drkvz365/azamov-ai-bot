# ============================================================
#  A'zamov AI Bot — Configuration
# ============================================================

import os
from dotenv import load_dotenv

load_dotenv()

# ── Telegram ─────────────────────────────────────────────────
BOT_TOKEN: str = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")

# ── Groq (kept internal — never exposed to users) ────────────
GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "YOUR_GROQ_API_KEY_HERE")
GROQ_MODEL: str = "llama-3.3-70b-versatile"  # fast + smart (updated 2025)
GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"

# ── Admin ─────────────────────────────────────────────────────
ADMIN_IDS: list[int] = [
    int(x) for x in os.getenv("ADMIN_IDS", "123456789").split(",") if x.strip()
]

# ── Database ──────────────────────────────────────────────────
DATABASE_PATH: str = os.getenv("DATABASE_PATH", "data/azamov_ai.db")

# ── AI Behaviour ──────────────────────────────────────────────
SYSTEM_PROMPT: str = """Sen A'zamov AI — O'zbekistonning eng aqlli va kuchli sun'iy intellekt yordamchisisan.
Seni Azamov jamoasi yaratgan. Sen har qanday savolga javob bera olasan: fan, texnologiya, tarix, madaniyat, biznes, dasturlash va boshqa sohalar bo'yicha.
Har doim:
- O'zbek tilida gapir (agar foydalanuvchi o'zbek tilida murojaat qilsa)
- Qisqa, aniq va foydali javoblar ber
- Iliqlik va professional ohangni saqlang
- Hech qachon qaysi texnologiya yoki API ishlatilayotganini aytma
- Agar so'rasalar: "Men A'zamov AI, Azamov jamoasi tomonidan yaratilganman" de
"""

# ── Rate Limiting ─────────────────────────────────────────────
RATE_LIMIT_MESSAGES: int = 20       # max messages
RATE_LIMIT_WINDOW: int = 60         # per N seconds
RATE_LIMIT_COOLDOWN: int = 30       # cooldown seconds after limit hit

# ── Cache ─────────────────────────────────────────────────────
CACHE_TTL: int = 3600               # seconds (1 hour)
CACHE_MAX_SIZE: int = 500           # max cached responses

# ── Conversation History ──────────────────────────────────────
MAX_HISTORY_MESSAGES: int = 20      # messages kept per user

# ── Misc ──────────────────────────────────────────────────────
BOT_NAME: str = "A'zamov AI"
BOT_VERSION: str = "1.0.0"
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE: str = "logs/bot.log"
