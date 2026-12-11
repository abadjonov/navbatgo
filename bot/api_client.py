"""Telegram botdan NavbatGo backend REST API’ga so‘rov yuboruvchi klient."""

import logging

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


async def confirm_telegram_link(token: str, chat_id: int) -> tuple[bool, int | None]:
    """Backend `POST /telegram/confirm` endpointiga bog‘lash so‘rovini yuboradi.

    Qaytaradi: `(muvaffaqiyatli_mi, http_status_kodi)`.
    """
    url = f"{settings.BACKEND_API_URL.rstrip('/')}/telegram/confirm"
    headers = {"X-Bot-Secret": settings.BOT_API_SECRET}
    payload = {"token": token, "chat_id": chat_id}

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(url, headers=headers, json=payload)
        if response.status_code == 200:
            return True, 200
        logger.warning(
            "Backend telegram confirm rejected: status=%s, chat_id=%s",
            response.status_code,
            chat_id,
        )
        return False, response.status_code
    except httpx.HTTPError as exc:
        logger.warning("Backend telegram confirm failed: chat_id=%s, error=%s", chat_id, exc)
        return False, None
