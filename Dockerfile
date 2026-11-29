
FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY . .

EXPOSE 8000

CMD ["sh", "-c", "alembic upgrade head || alembic stamp head && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-10000}"]

# CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-10000}"]

# CMD ["sh", "-c", "alembic upgrade head && python -c \"import asyncio; from app.database import engine, Base; import app.models_registry; from sqlalchemy import text; async def init(): async with engine.begin() as conn: await conn.execute(text('CREATE EXTENSION IF NOT EXISTS vector')); await conn.run_sync(Base.metadata.create_all); asyncio.run(init())\" && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-10000}"]

# CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]


# FROM python:3.12-slim

# WORKDIR /app

# ENV PYTHONDONTWRITEBYTECODE=1 \
#     PYTHONUNBUFFERED=1 \
#     UV_SYSTEM_PYTHON=1

# RUN apt-get update && apt-get install -y --no-install-recommends \
#     build-essential \
#     libpq-dev \
#     && rm -rf /var/lib/apt/lists/*

# COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# COPY pyproject.toml uv.lock ./
# RUN uv sync --frozen --no-dev --no-install-project

# COPY . .

# EXPOSE 8000

# # CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
# CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]