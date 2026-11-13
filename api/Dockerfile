FROM python:3.15-slim

# Copy uv binaries from the official image
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /uvx /bin/

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

# Install dependencies first so this layer is cached
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --locked --no-dev --no-install-project

# Copy application code
COPY app ./app

# Run as non-root user
RUN useradd --create-home --uid 1000 appuser
USER appuser

EXPOSE 8000

# exec replaces the shell so the app runs as PID 1 and receives stop signals
CMD ["sh", "-c", "exec fastapi run app/main.py --port ${PORT:-8000}"]
