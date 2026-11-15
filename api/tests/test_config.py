"""Tests for settings loading."""

from pathlib import Path

import pytest

from app.config import Settings
from tests.settings import TEST_SETTINGS, make_settings

API_DIR = Path(__file__).resolve().parents[1]


def test_env_file_is_resolved_from_the_api_folder() -> None:
    # A relative ".env" would depend on the directory the command runs from
    assert Settings.model_config.get("env_file") == API_DIR / ".env"


def test_make_settings_ignores_the_env_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("SUPABASE_URL=http://from-env-file\n")
    monkeypatch.setitem(Settings.model_config, "env_file", env_file)

    assert make_settings().supabase_url == TEST_SETTINGS["supabase_url"]


def test_make_settings_ignores_shell_variables(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SUPABASE_URL", "http://from-shell")

    assert make_settings().supabase_url == TEST_SETTINGS["supabase_url"]
