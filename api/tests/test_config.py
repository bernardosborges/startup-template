"""Tests for settings loading."""

from pathlib import Path

from app.config import Settings

API_DIR = Path(__file__).resolve().parents[1]


def test_env_file_is_resolved_from_the_api_folder() -> None:
    # A relative ".env" would depend on the directory the command runs from
    assert Settings.model_config.get("env_file") == API_DIR / ".env"
