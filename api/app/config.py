"""Application settings loaded from environment variables and `.env`."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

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

    # Web origins a browser may call the API from, comma-separated. Exact origins only:
    # previews use the production database, so their URLs are left out on purpose.
    cors_allow_origins: str = ""

    @property
    def cors_origins(self) -> list[str]:
        """`cors_allow_origins` as a list, without blanks or trailing slashes."""
        origins = (origin.strip().rstrip("/") for origin in self.cors_allow_origins.split(","))
        return [origin for origin in origins if origin]


@lru_cache
def get_settings() -> Settings:
    """Return the cached settings instance."""
    # Required fields are sourced from env vars, which pyright can't see
    return Settings()  # pyright: ignore[reportCallIssue]
