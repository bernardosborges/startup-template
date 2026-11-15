"""Tests for the logging pipeline."""

import logging

import pytest

from app.logging_config import configure_logging
from tests.settings import make_settings


@pytest.mark.parametrize("name", ["httpx", "httpcore", "httpx2", "httpcore2"])
def test_http_client_request_logs_are_silenced(name: str) -> None:
    configure_logging(make_settings())

    assert logging.getLogger(name).getEffectiveLevel() == logging.WARNING
