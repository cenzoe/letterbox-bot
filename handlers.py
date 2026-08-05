import logging
import time

from aiogram import Router, F, Bot
from aiogram.filters import CommandStart, Command, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError

import database as db
from keyboards import main_menu_kb, cancel_kb
from config import MESSAGE_COOLDOWN_SECONDS

router = Router()
logger = logging.getLogger(__name__)

# telegram_id -> oxirgi xabar yuborilgan vaqt (cooldown uchun, xotirada)
_last_message_time: dict[int, float] = {}


class SendMessage(StatesGroup):
    waiting_for_message = State()


async def _get_personal_link(bot: Bot, ref_code: str) -> str:
    me = await bot.get_me()
    return f"https://t.me/{me.username}?start={ref_code}"


def _welcome_text(link: str) -> str:
    return (
        "👋 Salom!\n\n"
        "📮 Bu sizning shaxsiy Letter Box linkingiz:\n\n"
        f"{link}\n\n"
        "Linkingizni do'stlaringizga yuboring va anonim xabarlar qabul qiling."
    )


def _help_text() -> str:
    return (
        "ℹ️ <b>Yordam</b>\n\n"
        "📮 Bu bot orqali siz shaxsiy link yaratasiz.\n"
        "Do'stlaringiz shu link orqali sizga <b>anonim</b> xabar yuborishi mumkin.\n\n"
        "Buyruqlar:\n"
        "/start — botni ishga tushirish\n"
        "/help — yordam"
    )


@router.message(CommandStart(deep_link=True))
async def start_with_ref(message: Message, command: CommandObject, state: FSMContext, bot: Bot):
    ref_code = command.args
    sender_id = message.from_user.id

    # Foydalanuvchi hali ro'yxatdan o'tmagan bo'lsa, avtomatik yaratamiz
    db.create_user(sender_id)

    owner = db.get_user_by_ref_code(ref_code)
    if owner is None:
        await message.answer(
            "⚠️ Bu link noto'g'ri yoki eskirgan.",
            reply_markup=main_menu_kb(),
        )
        return

    if owner["telegram_id"] == sender_id:
        await message.answer("🙂 Bu sizning shaxsiy linkingiz — o'zingizga xabar yubora olmaysiz.")
        return

    await state.update_data(recipient_id=owner["telegram_id"])
    await state.set_state(SendMessage.waiting_for_message)

    await message.answer(
        "✉️ Siz anonim xabar yubormoqdasiz.\n\nXabaringizni yozing:",
        reply_markup=cancel_kb(),
    )


@router.message(CommandStart())
async def start_plain(message: Message, bot: Bot):
    ref_code = db.create_user(message.from_user.id)
    link = await _get_personal_link(bot, ref_code)
    await message.answer(_welcome_text(link), reply_markup=main_menu_kb())


@router.message(Command("help"))
async def help_command(message: Message):
    await message.answer(_help_text(), reply_markup=main_menu_kb())


@router.callback_query(F.data == "help")
async def help_callback(callback: CallbackQuery):
    await callback.message.edit_text(_help_text(), reply_markup=main_menu_kb())
    await callback.answer()


@router.callback_query(F.data == "my_link")
async def my_link_callback(callback: CallbackQuery, bot: Bot):
    ref_code = db.create_user(callback.from_user.id)
    link = await _get_personal_link(bot, ref_code)
    await callback.message.edit_text(_welcome_text(link), reply_markup=main_menu_kb())
    await callback.answer()


@router.callback_query(F.data == "cancel")
async def cancel_callback(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("❌ Bekor qilindi.", reply_markup=main_menu_kb())
    await callback.answer()


@router.message(SendMessage.waiting_for_message, F.text)
async def process_anonymous_message(message: Message, state: FSMContext, bot: Bot):
    sender_id = message.from_user.id

    # Oddiy cooldown — spamning oldini olish
    now = time.monotonic()
    last_time = _last_message_time.get(sender_id, 0)
    if now - last_time < MESSAGE_COOLDOWN_SECONDS:
        await message.answer("⏳ Iltimos, biroz kuting va qayta urinib ko'ring.")
        return

    data = await state.get_data()
    recipient_id = data.get("recipient_id")

    if recipient_id is None:
        await state.clear()
        await message.answer("⚠️ Xatolik yuz berdi. Qaytadan urinib ko'ring: /start")
        return

    try:
        # Yangi xabar sifatida yuboramiz (forward emas) — sender ma'lumotlari chiqmasligi uchun
        await bot.send_message(
            chat_id=recipient_id,
            text=f"📩 Sizga yangi anonim xabar keldi:\n\n{message.text}",
        )
        _last_message_time[sender_id] = now
        await message.answer("✅ Xabaringiz anonim tarzda yuborildi!", reply_markup=main_menu_kb())
    except TelegramForbiddenError:
        await message.answer("⚠️ Xabarni yuborib bo'lmadi — qabul qiluvchi botni bloklagan.")
    except TelegramBadRequest as e:
        logger.warning("Xabar yuborishda xatolik: %s", e)
        await message.answer("⚠️ Xabarni yuborishda xatolik yuz berdi.")
    finally:
        await state.clear()


@router.message(SendMessage.waiting_for_message)
async def reject_non_text_in_state(message: Message):
    await message.answer(
        "⚠️ Hozircha faqat text xabarlarni yuborish mumkin.",
        reply_markup=cancel_kb(),
    )


@router.message(F.text)
async def fallback_text(message: Message, bot: Bot):
    # FSM holatida bo'lmagan har qanday oddiy text uchun asosiy menyuni ko'rsatamiz
    ref_code = db.create_user(message.from_user.id)
    link = await _get_personal_link(bot, ref_code)
    await message.answer(_welcome_text(link), reply_markup=main_menu_kb())


@router.message()
async def reject_non_text(message: Message):
    await message.answer("⚠️ Hozircha faqat text xabarlarni yuborish mumkin.")
