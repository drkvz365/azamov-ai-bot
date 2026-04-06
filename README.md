# 🤖 A'zamov AI Bot

> O'zbekistonning eng kuchli Telegram AI yordamchisi — ChatGPT darajasida, mahalliy til bilan.

---

## 📦 Loyiha tuzilmasi

```
azamov_ai_bot/
├── bot.py                  # Asosiy fayl — ishga tushirish nuqtasi
├── config.py               # Barcha sozlamalar
├── database.py             # SQLite ma'lumotlar bazasi
├── admin_panel.py          # Admin panel handlerlari
├── requirements.txt        # Python kutubxonalari
├── .env.example            # Muhit o'zgaruvchilari namunasi
├── handlers/
│   ├── __init__.py
│   ├── start.py            # /start, ro'yxatga olish, obuna
│   └── chat.py             # AI chat asosiy handler
├── keyboards/
│   ├── __init__.py
│   ├── user_kb.py          # Foydalanuvchi tugmalari
│   └── admin_kb.py         # Admin tugmalari
├── utils/
│   ├── __init__.py
│   ├── ai_client.py        # Groq API mijozi + kesh
│   ├── rate_limiter.py     # Anti-spam tizimi
│   ├── subscription.py     # Obuna tekshirish
│   └── logger.py           # Log tizimi
├── data/                   # SQLite DB (auto-yaratiladi)
└── logs/                   # Log fayllari (auto-yaratiladi)
```

---

## ⚡ O'rnatish va ishga tushirish

### 1. Talablar

- Python 3.10 yoki undan yuqori
- [Groq API kalit](https://console.groq.com) (bepul)
- Telegram Bot Token ([@BotFather](https://t.me/BotFather) orqali)

---

### 2. Klonlash

```bash
git clone https://github.com/your-repo/azamov-ai-bot.git
cd azamov-ai-bot
```

---

### 3. Virtual muhit yaratish (tavsiya etiladi)

```bash
python -m venv venv

# Linux/Mac
source venv/bin/activate

# Windows
venv\Scripts\activate
```

---

### 4. Kutubxonalarni o'rnatish

```bash
pip install -r requirements.txt
```

---

### 5. Muhit o'zgaruvchilarini sozlash

```bash
cp .env.example .env
```

`.env` faylini tahrirlang:

```env
BOT_TOKEN=your_telegram_bot_token
GROQ_API_KEY=your_groq_api_key
ADMIN_IDS=your_telegram_user_id
DATABASE_PATH=data/azamov_ai.db
LOG_LEVEL=INFO
```

> **Telegram User ID ni qanday topish?** [@userinfobot](https://t.me/userinfobot) ga /start yuboring.

---

### 6. Botni ishga tushirish

```bash
python bot.py
```

---

## 🔧 Xususiyatlar

### 🤖 AI Chat
- Groq API (Llama 3 70B) orqali ultra-tez javoblar
- O'zbek tili prioritet
- Suhbat tarixi saqlanadi (har foydalanuvchi uchun)
- Kesh tizimi — takroriy savollarga tez javob

### 🔐 Ro'yxatga olish
- Telefon raqam orqali ro'yxatga olish
- SQLite da to'liq ma'lumot saqlash

### 📢 Majburiy Obuna
- Admin kanallar qo'shishi/o'chirishi mumkin
- Har xabar oldidan obuna tekshiriladi
- Chiroyli inline tugmalar

### 👨‍💻 Admin Panel
- `/admin` buyrug'i bilan kirish
- Statistika ko'rish
- Foydalanuvchilar ro'yxati
- Broadcast xabar yuborish
- Alohida foydalanuvchiga DM
- Kanallar boshqaruvi

### 🛡 Anti-Spam
- Har foydalanuvchi uchun 60 soniyada 20 ta xabar limiti
- Limitga yetganda 30 soniya kutish
- Avtomatik tiklanish

---

## 📊 Ma'lumotlar bazasi jadvallari

| Jadval | Tavsif |
|--------|--------|
| `users` | Foydalanuvchilar ma'lumoti |
| `channels` | Majburiy obuna kanallar |
| `messages` | Suhbat tarixi |
| `daily_stats` | Kunlik statistika |
| `broadcasts` | Broadcast tarixi |

---

## 🚀 Production (VPS) da deploy qilish

### systemd service yaratish

```ini
# /etc/systemd/system/azamov-ai-bot.service

[Unit]
Description=A'zamov AI Telegram Bot
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/azamov-ai-bot
Environment=PATH=/home/ubuntu/azamov-ai-bot/venv/bin
ExecStart=/home/ubuntu/azamov-ai-bot/venv/bin/python bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable azamov-ai-bot
sudo systemctl start azamov-ai-bot
sudo systemctl status azamov-ai-bot
```

### Loglarni ko'rish

```bash
sudo journalctl -u azamov-ai-bot -f
# yoki
tail -f logs/bot.log
```

---

## 🔑 Groq API kalitini olish

1. [console.groq.com](https://console.groq.com) ga kiring
2. "API Keys" bo'limiga o'ting
3. "Create API Key" tugmasini bosing
4. Kalitni nusxalang va `.env` fayliga qo'ying

**Groq bepul tier:** kuniga millions of tokens — bu bot uchun yetarli!

---

## 📞 Yordam

Admin: [@your_username](https://t.me/your_username)

---

*A'zamov jamoasi tomonidan ❤️ bilan yaratildi*
