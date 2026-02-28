"""
Configuration management for Telegram YouTube Summarizer Bot.
Handles environment variables and application settings.
"""

import os
import logging
from typing import Optional, List
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings:
    """Application settings loaded from environment variables."""

    # Telegram Bot Configuration
    TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    ALLOWED_USER_IDS: Optional[List[int]] = None

    # OpenClaw LLM Configuration
    OPENCLAW_API_URL: str = os.getenv("OPENCLAW_API_URL", "http://localhost:8000")
    OPENCLAW_MODEL: str = os.getenv("OPENCLAW_MODEL", "openclaw")
    LLM_TIMEOUT: int = 60  # seconds
    LLM_MAX_TOKENS: int = 2048

    # Application Configuration
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development").lower()
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "DEBUG").upper()

    # Transcript Configuration
    MAX_TRANSCRIPT_WORDS: int = 20000
    CHUNK_SIZE: int = 3000  # words per chunk for long transcripts

    # Session Configuration
    SESSION_TIMEOUT: int = 3600  # 1 hour in seconds
    MAX_CHAT_HISTORY: int = 50

    # Language Configuration
    DEFAULT_LANGUAGE: str = "English"
    SUPPORTED_LANGUAGES: List[str] = ["English", "Hindi"]

    def __init__(self):
        """Initialize settings with validation."""
        self._validate()

    def _validate(self) -> None:
        """Validate critical configuration values."""
        if not self.TELEGRAM_BOT_TOKEN:
            raise ValueError(
                "TELEGRAM_BOT_TOKEN is not set. "
                "Please set it in .env file or environment variable."
            )

        # Parse allowed user IDs if provided
        allowed_users_str = os.getenv("ALLOWED_USER_IDS", "")
        if allowed_users_str:
            try:
                self.ALLOWED_USER_IDS = [
                    int(uid.strip()) for uid in allowed_users_str.split(",")
                ]
            except ValueError as e:
                logging.warning(f"Invalid ALLOWED_USER_IDS format: {e}")

    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.ENVIRONMENT == "production"

    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.ENVIRONMENT == "development"


# Global settings instance
settings = Settings()


def setup_logging() -> None:
    """Configure logging based on settings."""
    logging.basicConfig(
        level=getattr(logging, settings.LOG_LEVEL, logging.DEBUG),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("telegram").setLevel(logging.INFO)
