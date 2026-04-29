from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _get_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "y", "on"}


def _get_int_or_none(name: str) -> int | None:
    raw = os.getenv(name, "").strip()
    return int(raw) if raw.isdigit() else None


def _get_str(name: str, default: str = "") -> str:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip() or default


@dataclass(frozen=True)
class Settings:
    vk_group_token: str = _get_str("VK_GROUP_TOKEN")
    vk_confirmation_token: str = _get_str("VK_CONFIRMATION_TOKEN")
    vk_secret: str = _get_str("VK_SECRET")
    vk_group_id: int | None = _get_int_or_none("VK_GROUP_ID")
    vk_api_version: str = _get_str("VK_API_VERSION", "5.199")

    # Бесплатный Render-деплой работает на SQLite. Для продакшена можно указать
    # внешний PostgreSQL URL через DATABASE_URL.
    database_url: str = _get_str("DATABASE_URL", "sqlite:///./bot.sqlite3")
    port: int = int(_get_str("PORT", "10000"))
    public_base_url: str = _get_str("PUBLIC_BASE_URL")

    bot_name: str = _get_str("BOT_NAME", "Мелкодел")
    default_timezone: str = _get_str("DEFAULT_TIMEZONE", "Europe/Moscow")
    default_daily_time: str = _get_str("DEFAULT_DAILY_TIME", "09:00")
    default_reminder_time: str = _get_str("DEFAULT_REMINDER_TIME", "20:00")
    enable_internal_scheduler: bool = _get_bool("ENABLE_INTERNAL_SCHEDULER", True)

    admin_token: str = _get_str("ADMIN_TOKEN")
    cron_secret: str = _get_str("CRON_SECRET")

    # DeepSeek AI integration
    deepseek_api_key: str = _get_str("DEEPSEEK_API_KEY")
    ai_enabled: bool = _get_bool("AI_ENABLED", True)

    def sqlalchemy_url(self) -> str:
        # Some providers still expose postgres:// URLs; SQLAlchemy expects postgresql://.
        if self.database_url.startswith("postgres://"):
            return "postgresql://" + self.database_url[len("postgres://") :]
        return self.database_url


settings = Settings()
