"""Application settings loaded from environment variables and `.env`."""

from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application configuration.

    Values come from environment variables and from an optional `.env` file.
    Unrelated environment variables are ignored.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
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
