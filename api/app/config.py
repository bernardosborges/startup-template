"""Application settings loaded from environment variables and `.env`."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

# api/.env, resolved from this file so it loads from any working directory
_ENV_FILE = Path(__file__).resolve().parents[1] / ".env"


class Settings(BaseSettings):
    """Typed application configuration.

    Values come from environment variables and from an optional `.env` file.
    Unrelated environment variables are ignored.
    """

    model_config = SettingsConfigDict(
        env_file=_ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
    )

    environment: Literal["development", "staging", "production"] = "development"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    supabase_url: str
    supabase_publishable_key: str
    supabase_secret_key: SecretStr


@lru_cache
def get_settings() -> Settings:
    """Return the cached settings instance."""
    # Required fields are sourced from env vars, which pyright can't see
    return Settings()  # pyright: ignore[reportCallIssue]
