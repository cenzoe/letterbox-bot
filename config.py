import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN .env faylida topilmadi. .env faylini tekshiring.")

DB_PATH = os.getenv("DB_PATH", "letterbox.db")

# Spamga qarshi oddiy cooldown (soniyalarda)
MESSAGE_COOLDOWN_SECONDS = int(os.getenv("MESSAGE_COOLDOWN_SECONDS", "3"))
