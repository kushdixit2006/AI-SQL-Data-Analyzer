from dataclasses import dataclass
import os

from dotenv import load_dotenv

from config.constants import DEFAULT_GROQ_MODEL, DEFAULT_TEMPERATURE

load_dotenv()


@dataclass(frozen=True)
class AppSettings:
    """Centralized runtime settings."""

    groq_api_key: str
    groq_model: str = DEFAULT_GROQ_MODEL
    temperature: float = DEFAULT_TEMPERATURE
    mysql_pool_size: int = 5
    mysql_max_overflow: int = 10
    mysql_pool_recycle: int = 3600


def get_settings() -> AppSettings:
    """Load settings from environment variables."""
    return AppSettings(
        groq_api_key=os.getenv("GROQ_API_KEY", ""),
        groq_model=os.getenv("GROQ_MODEL", DEFAULT_GROQ_MODEL),
        temperature=float(os.getenv("LLM_TEMPERATURE", DEFAULT_TEMPERATURE)),
        mysql_pool_size=int(os.getenv("MYSQL_POOL_SIZE", "5")),
        mysql_max_overflow=int(os.getenv("MYSQL_MAX_OVERFLOW", "10")),
        mysql_pool_recycle=int(os.getenv("MYSQL_POOL_RECYCLE", "3600")),
    )
