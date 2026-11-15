"""CORS for the web origins that call the API straight from the browser."""

from collections.abc import Callable

from starlette.middleware.cors import CORSMiddleware
from starlette.types import ASGIApp, Receive, Scope, Send

from app.config import Settings


def build_cors(app: ASGIApp, settings: Settings) -> ASGIApp:
    """Wrap `app` in CORS for the configured origins, or return it as is when there are none."""
    origins = settings.cors_origins
    if not origins:
        return app
    return CORSMiddleware(
        app,
        allow_origins=origins,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
        # The token travels as a bearer header, never as a cookie
        allow_credentials=False,
    )


class SettingsCORSMiddleware:
    """CORS whose origins come from the settings, read on the first request.

    Middleware is added when the module is imported, before any environment is guaranteed (CI
    runs the tests without one), so the settings are read lazily instead.
    """

    def __init__(self, app: ASGIApp, settings: Callable[[], Settings]) -> None:
        self._app = app
        self._settings = settings
        self._handler: ASGIApp | None = None

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if self._handler is None:
            self._handler = build_cors(self._app, self._settings())
        await self._handler(scope, receive, send)
