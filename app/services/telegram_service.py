"""Telegram hisobini bog‘lash va webhook `/start` xabarlarini qayta ishlash servisi."""

import enum

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.user import User


class TelegramLinkResult(str, enum.Enum):
    """Telegram hisobini token orqali bog‘lash natijasi."""

    LINKED = "linked"
    TOKEN_NOT_FOUND = "token_not_found"
    CHAT_ALREADY_LINKED = "chat_already_linked"


WELCOME_MESSAGE = (
    "👋 NavbatGo botiga xush kelibsiz!\n\n"
    "Navbatlar haqida xabarnoma olish uchun NavbatGo profil sozlamalaridan "
    "“Telegramni bog‘lash” tugmasini bosing yoki /api/v1/telegram/link "
    "orqali olingan maxsus havolaga kiring."
)

LINKED_MESSAGE = "✅ Hisobingiz bog‘landi! Endi navbatlaringiz haqida xabar olasiz."
INVALID_TOKEN_MESSAGE = (
    "❌ Bog‘lash havolasi yaroqsiz yoki eskirgan. Iltimos, yangi havola oling."
)
CHAT_ALREADY_LINKED_MESSAGE = (
    "⚠️ Bu Telegram hisobi allaqachon boshqa akkauntga bog‘langan."
)


def link_account(db: Session, token: str, chat_id: int) -> TelegramLinkResult:
    """Bir martalik token bo‘yicha foydalanuvchini topib `telegram_chat_id` ni bog‘laydi."""
    user = db.scalar(select(User).where(User.telegram_link_token == token))
    if user is None:
        return TelegramLinkResult.TOKEN_NOT_FOUND

    user.telegram_chat_id = chat_id
    user.telegram_link_token = None
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return TelegramLinkResult.CHAT_ALREADY_LINKED

    return TelegramLinkResult.LINKED


def _extract_start_command(text: str) -> tuple[bool, str]:
    """Matn `/start` buyrug‘i ekanini tekshiradi va deep-link argumentini ajratadi."""
    cleaned = text.strip()
    if not cleaned:
        return False, ""

    parts = cleaned.split(maxsplit=1)
    command = parts[0].lower()
    bot_username = settings.TELEGRAM_BOT_USERNAME.lstrip("@").lower()

    is_start = command == "/start" or (
        bool(bot_username) and command == f"/start@{bot_username}"
    )
    if not is_start:
        return False, ""

    token = parts[1].strip() if len(parts) > 1 else ""
    return True, token


def handle_webhook_message(db: Session, text: str | None, chat_id: int) -> str | None:
    """Telegram webhook’dan kelgan matnli xabarni qayta ishlaydi va javob matnini qaytaradi."""
    if not text:
        return None

    is_start, token = _extract_start_command(text)
    if not is_start:
        return None

    if not token:
        return WELCOME_MESSAGE

    result = link_account(db, token=token, chat_id=chat_id)
    if result is TelegramLinkResult.LINKED:
        return LINKED_MESSAGE
    if result is TelegramLinkResult.CHAT_ALREADY_LINKED:
        return CHAT_ALREADY_LINKED_MESSAGE
    return INVALID_TOKEN_MESSAGE
