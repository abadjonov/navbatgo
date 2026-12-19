"""Telegram hisobini bog‘lash (`/api/v1/telegram/*`) Pydantic v2 sxemalari."""

from pydantic import BaseModel, ConfigDict, Field


class TelegramLinkResponse(BaseModel):
    """Telegram bog‘lash havolasi javob sxemasi (§15.2)."""

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [{"link": "https://t.me/NavbatGoBot?start=Xk3pQ9vT2mLw8aR1"}]
        }
    )

    link: str


class TelegramConfirmRequest(BaseModel):
    """Telegram botdan keladigan bog‘lashni tasdiqlash so‘rovi (§15.2)."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [{"token": "Xk3pQ9vT2mLw8aR1", "chat_id": 123456789}]
        },
    )

    token: str = Field(min_length=1, max_length=64)
    chat_id: int


class TelegramConfirmResponse(BaseModel):
    """Telegram hisobi bog‘langanini tasdiqlovchi javob sxemasi."""

    model_config = ConfigDict(json_schema_extra={"examples": [{"status": "ok"}]})

    status: str = "ok"


class TelegramChat(BaseModel):
    """Telegram webhook `message.chat` obyekti."""

    model_config = ConfigDict(extra="ignore")

    id: int


class TelegramMessage(BaseModel):
    """Telegram webhook `message` obyekti."""

    model_config = ConfigDict(extra="ignore")

    chat: TelegramChat
    text: str | None = None


class TelegramWebhookUpdate(BaseModel):
    """Telegram Bot API webhook orqali keladigan `Update` sxemasi."""

    model_config = ConfigDict(
        extra="ignore",
        json_schema_extra={
            "examples": [
                {
                    "update_id": 100001,
                    "message": {
                        "chat": {"id": 123456789},
                        "text": "/start Xk3pQ9vT2mLw8aR1",
                    },
                }
            ]
        },
    )

    update_id: int | None = None
    message: TelegramMessage | None = None
