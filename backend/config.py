"""
Centralized configuration via pydantic-settings.
Loads values from .env file with sensible defaults.
"""

from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # OpenAI / OpenRouter
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL_NAME: str = "gpt-4o-mini"
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"

    # Storage paths
    CHROMA_PERSIST_DIR: str = "./chroma_db"
    SQLITE_DB_PATH: str = "./memory.db"

    # API
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "allow"

    @property
    def has_openai_key(self) -> bool:
        """Check if a valid OpenAI API key is configured."""
        return bool(self.OPENAI_API_KEY) and self.OPENAI_API_KEY != "sk-your-key-here"


# Singleton settings instance
settings = Settings()
