"""Tests for the logging pipeline."""

import logging

import pytest
from pydantic import SecretStr

from app.config import Settings
from app.logging_config import configure_logging


def _settings() -> Settings:
    return Settings(
        supabase_url="http://localhost:54321",
        supabase_publishable_key="test-publishable-key",  # pragma: allowlist secret
        supabase_secret_key=SecretStr("test-secret-key"),  # pragma: allowlist secret
    )


@pytest.mark.parametrize("name", ["httpx", "httpcore", "httpx2", "httpcore2"])
def test_http_client_request_logs_are_silenced(name: str) -> None:
    configure_logging(_settings())

    assert logging.getLogger(name).getEffectiveLevel() == logging.WARNING
