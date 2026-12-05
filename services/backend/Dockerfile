FROM ghcr.io/astral-sh/uv:0.13.9 AS uv
FROM python:3.12-slim AS build

COPY --from=uv /uv /bin/uv
WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

FROM python:3.12-slim
WORKDIR /app
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
RUN adduser --system --no-create-home --group app
COPY --from=build /app/.venv .venv
COPY --chown=app:app app app
COPY --chown=app:app migrations migrations
USER app
EXPOSE 8000
CMD ["sh", "-c", "exec uvicorn app.main:create_app --factory --host 0.0.0.0 --port \"${PORT:-8000}\" --no-access-log"]
