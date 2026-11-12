"""FastAPI application entry point."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI

from app.config import get_settings
from app.logging_config import configure_logging

logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None]:
    """Set up resources on startup and release them on shutdown."""
    settings = get_settings()
    configure_logging(settings)
    logger.info("app.started", environment=settings.environment)
    try:
        yield
    finally:
        # Close clients and pools here as they are added
        logger.info("app.stopped")


app = FastAPI(title="API", lifespan=lifespan)


@app.get("/health")
async def health() -> dict[str, str]:
    """Liveness probe for the platform; intentionally not logged."""
    return {"status": "ok"}
