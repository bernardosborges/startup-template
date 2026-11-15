"""Tests for CORS: only the configured web origins may call the API from a browser."""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.cors import SettingsCORSMiddleware
from tests.settings import make_settings

PRODUCTION = "https://app.example.com"
LOCAL = "http://localhost:3000"
PREVIEW = "https://web-git-feat-x-team.vercel.app"


def _client(origins: str) -> TestClient:
    app = FastAPI()

    @app.post("/items")
    async def create() -> dict[str, str]:
        return {"ok": "yes"}

    app.add_middleware(SettingsCORSMiddleware, settings=lambda: make_settings(cors_allow_origins=origins))
    return TestClient(app)


def _preflight_headers(origin: str) -> dict[str, str]:
    return {
        "Origin": origin,
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "authorization",
    }


def test_origins_are_split_trimmed_and_without_trailing_slashes() -> None:
    settings = make_settings(cors_allow_origins=f" {PRODUCTION}/ ,,{LOCAL} ")

    assert settings.cors_origins == [PRODUCTION, LOCAL]


@pytest.mark.parametrize("origin", [PRODUCTION, LOCAL])
def test_allowed_origin_gets_cors_headers(origin: str) -> None:
    client = _client(f"{PRODUCTION},{LOCAL}")

    preflight = client.options("/items", headers=_preflight_headers(origin))
    response = client.post("/items", headers={"Origin": origin})

    assert preflight.status_code == 200
    assert preflight.headers["access-control-allow-origin"] == origin
    assert "POST" in preflight.headers["access-control-allow-methods"]
    assert "authorization" in preflight.headers["access-control-allow-headers"].lower()
    # Bearer token, not cookies
    assert "access-control-allow-credentials" not in preflight.headers
    assert response.headers["access-control-allow-origin"] == origin


@pytest.mark.parametrize("origin", [PREVIEW, "https://evil.example.com"])
def test_unknown_origin_gets_no_cors_headers(origin: str) -> None:
    client = _client(f"{PRODUCTION},{LOCAL}")

    preflight = client.options("/items", headers=_preflight_headers(origin))
    response = client.post("/items", headers={"Origin": origin})

    assert preflight.status_code == 400
    assert "access-control-allow-origin" not in preflight.headers
    assert "access-control-allow-origin" not in response.headers


def test_empty_setting_allows_no_origin() -> None:
    client = _client("")

    preflight = client.options("/items", headers=_preflight_headers(LOCAL))
    response = client.post("/items", headers={"Origin": LOCAL})

    assert "access-control-allow-origin" not in preflight.headers
    assert response.status_code == 200
    assert "access-control-allow-origin" not in response.headers
