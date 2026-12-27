import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    telegram_token: str
    owner_id: int
    api_key: str
    model: str
    base_url: str
    interval_minutes: int
    database_path: str


def load_settings():
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    owner = os.getenv("TELEGRAM_OWNER_ID", "").strip()
    key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not token or token == "replace_me":
        raise RuntimeError("Set TELEGRAM_BOT_TOKEN in .env")
    if not owner.isdigit():
        raise RuntimeError("Set TELEGRAM_OWNER_ID to your numeric Telegram user ID")
    if not key or key == "replace_me":
        raise RuntimeError("Set OPENROUTER_API_KEY in .env")
    return Settings(
        token,
        int(owner),
        key,
        os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini"),
        os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
        max(30, int(os.getenv("AGENT_INTERVAL_MINUTES", "360"))),
        os.getenv("DATABASE_PATH", "data/nexus.sqlite3"),
    )
