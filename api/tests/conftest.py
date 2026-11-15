"""Shared fixtures: no test reads `api/.env`."""

from collections.abc import Iterator

import pytest

from app import main
from app.config import get_settings
from tests.settings import make_settings


@pytest.fixture(autouse=True)
def isolated_settings(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    # A lambda, not make_settings itself: FastAPI would read **overrides as a required query param
    main.app.dependency_overrides[get_settings] = lambda: make_settings()
    # The lifespan calls get_settings directly, outside dependency injection
    monkeypatch.setattr(main, "get_settings", make_settings)
    yield
    main.app.dependency_overrides.clear()
