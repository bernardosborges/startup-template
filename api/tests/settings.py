"""Settings for tests, built without reading `api/.env`."""

from typing import Any

from app.config import Settings

# Fake values for every required Settings field
TEST_SETTINGS: dict[str, Any] = {
    "supabase_url": "http://localhost:54321",
    "supabase_publishable_key": "test-publishable-key",  # pragma: allowlist secret
}


def make_settings(**overrides: Any) -> Settings:
    """Build settings from TEST_SETTINGS plus overrides, ignoring `api/.env`."""
    # _env_file is a runtime init option that pyright's synthesized __init__ doesn't list
    return Settings(_env_file=None, **{**TEST_SETTINGS, **overrides})  # pyright: ignore[reportCallIssue]
