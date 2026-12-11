"""NavbatGo aiogram 3 Telegram botini ishga tushirish nuqtasi (`python -m bot.main`)."""

import asyncio
import logging

from aiogram import Bot, Dispatcher

from app.core.config import settings
from bot.handlers import router

logger = logging.getLogger(__name__)


async def main() -> None:
    """Telegram bot polling jarayonini ishga tushiradi."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )
    if not settings.TELEGRAM_BOT_TOKEN:
        raise RuntimeError("TELEGRAM_BOT_TOKEN muhit o‘zgaruvchisi belgilanmagan.")

    bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)

    logger.info("Starting NavbatGo Telegram bot polling")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
