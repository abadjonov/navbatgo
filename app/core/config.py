"""Ilova konfiguratsiyasi (.env o‘zgaruvchilari)."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Loyihaning barcha muhit o‘zgaruvchilarini yuklaydi va tekshiradi."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # App
    APP_NAME: str = "NavbatGo"
    DEBUG: bool = False
    TIMEZONE: str = "Asia/Tashkent"

    # Database
    DATABASE_URL: str
    TEST_DATABASE_URL: str = ""

    # JWT
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    # Telegram
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_BOT_USERNAME: str = ""
    BOT_API_SECRET: str = ""
    BACKEND_API_URL: str = "http://localhost:8000/api/v1"

    # Reminders
    REMINDER_MINUTES_BEFORE: int = 120

    @property
    def cors_origins_list(self) -> list[str]:
        """Vergul bilan ajratilgan CORS manzillarini ro‘yxatga aylantiradi."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


settings = Settings()
