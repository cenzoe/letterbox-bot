import sqlite3
import secrets
from datetime import datetime, timezone

from config import DB_PATH

# Bitta connection butun bot uchun yetarli (kichik bot, minimal query'lar).
# check_same_thread=False — aiogram turli task'larda ham xavfsiz ishlatish uchun.
_conn = sqlite3.connect(DB_PATH, check_same_thread=False)
_conn.execute("PRAGMA journal_mode=WAL")


def init_db() -> None:
    """Database va jadvalni yaratadi (agar mavjud bo'lmasa)."""
    _conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            telegram_id INTEGER PRIMARY KEY,
            ref_code TEXT UNIQUE NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    _conn.commit()


def _generate_ref_code() -> str:
    """Taxmin qilish qiyin bo'lgan unique kod yaratadi."""
    return secrets.token_urlsafe(6)  # ~8 belgili, URL-safe


def get_user_by_telegram_id(telegram_id: int) -> sqlite3.Row | None:
    _conn.row_factory = sqlite3.Row
    cur = _conn.execute(
        "SELECT * FROM users WHERE telegram_id = ?", (telegram_id,)
    )
    return cur.fetchone()


def get_user_by_ref_code(ref_code: str) -> sqlite3.Row | None:
    _conn.row_factory = sqlite3.Row
    cur = _conn.execute(
        "SELECT * FROM users WHERE ref_code = ?", (ref_code,)
    )
    return cur.fetchone()


def create_user(telegram_id: int) -> str:
    """Yangi foydalanuvchi yaratadi va uning ref_code'ini qaytaradi.

    Agar foydalanuvchi allaqachon mavjud bo'lsa, mavjud ref_code qaytariladi.
    """
    existing = get_user_by_telegram_id(telegram_id)
    if existing:
        return existing["ref_code"]

    while True:
        ref_code = _generate_ref_code()
        try:
            _conn.execute(
                "INSERT INTO users (telegram_id, ref_code, created_at) VALUES (?, ?, ?)",
                (telegram_id, ref_code, datetime.now(timezone.utc).isoformat()),
            )
            _conn.commit()
            return ref_code
        except sqlite3.IntegrityError:
            # ref_code to'qnashuvi juda kam ehtimol, lekin xavfsizlik uchun qayta urinamiz
            continue
