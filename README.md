# 📮 Letter Box Bot

Telegram uchun anonim xabarlar botı. Har bir foydalanuvchi o'zining shaxsiy linkini oladi va shu link orqali kelgan xabarlar unga **anonim tarzda** yetkaziladi.

## Features

- Har bir foydalanuvchi uchun unique, taxmin qilib bo'lmaydigan shaxsiy link (`ref_code`)
- Deep-link (`/start <ref_code>`) orqali anonim xabar yuborish oqimi
- Yuboruvchining ID'si va username'i qabul qiluvchiga hech qachon ko'rsatilmaydi (forward emas, yangi xabar sifatida yuboriladi)
- Hozircha faqat **text** xabarlar qo'llab-quvvatlanadi
- Aiogram FSM orqali holat boshqaruvi (`waiting_for_message`)
- SQLite (`sqlite3`, hech qanday ORM'siz)
- O'ziga o'zi xabar yuborishning oldi olingan
- Oddiy spam-cooldown (default: 3 soniya)
- Recipient botni bloklagan bo'lsa ham bot crash bo'lmaydi (`TelegramForbiddenError` ushlanadi)

## Loyiha strukturasi

```text
letter-box/
│
├── main.py          # Bot ishga tushirish nuqtasi
├── database.py       # SQLite bilan ishlash
├── handlers.py        # Barcha handler va FSM logikasi
├── keyboards.py       # Inline klaviaturalar
├── config.py          # .env orqali konfiguratsiya
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation

```bash
git clone <repo-url>
cd letter-box
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## .env sozlash

`.env.example` faylidan nusxa oling:

```bash
cp .env.example .env
```

`.env` faylini oching va `BOT_TOKEN` qiymatini [@BotFather](https://t.me/BotFather) dan olingan token bilan almashtiring:

```text
BOT_TOKEN=123456789:AAExampleTokenHere
DB_PATH=letterbox.db
MESSAGE_COOLDOWN_SECONDS=3
```

`.env` fayli `.gitignore`da bo'lgani uchun GitHub'ga tushmaydi.

## Ishga tushirish

```bash
python main.py
```

Bot ishga tushgach, Telegram'da botga `/start` yuboring — shaxsiy linkingiz avtomatik yaratiladi.

## Qanday ishlaydi

1. Foydalanuvchi A `/start` qiladi → unga `t.me/BOT_USERNAME?start=abc123` linki beriladi.
2. A shu linkni foydalanuvchi B'ga yuboradi.
3. B link orqali botga kiradi (`/start abc123`) → bot uni "xabar yozish" holatiga o'tkazadi (FSM).
4. B text xabar yozadi → bot uni A'ga anonim tarzda (sender ma'lumotisiz) yuboradi.
5. A xabarni oladi, lekin kim yuborganini bilmaydi.

## Eslatma

Bu loyiha ataylab minimal qilib qurilgan — Docker, Redis, PostgreSQL yoki qo'shimcha framework'lar ishlatilmagan. Kichik va tez botlar uchun `Aiogram 3.x + SQLite` kombinatsiyasi yetarli.
