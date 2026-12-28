FROM ghcr.io/astral-sh/uv:0.13.7 AS uv

FROM python:3.13-slim AS builder
COPY --from=uv /uv /uvx /bin/
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY src ./src
COPY README.md ./README.md
RUN uv sync --frozen --no-dev --no-editable

FROM python:3.13-slim AS runtime
# Patch vulnerable packages inherited from the upstream Python image; these are not app dependencies.
RUN python -m pip install --no-cache-dir --upgrade \
    "msgpack>=1.2.3" \
    "setuptools>=84.1.0" \
    "urllib3>=2.8.0"
RUN addgroup --system app && adduser --system --ingroup app app
COPY --from=builder --chown=app:app /app/.venv /app/.venv

# Keep superseded vulnerable base-layer packages out of the published image.
FROM scratch AS final
COPY --from=runtime / /
ENV PATH="/app/.venv/bin:/usr/local/bin:/usr/local/sbin:/usr/bin:/usr/sbin:/bin:/sbin" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD ["python", "-c", "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.environ.get('PORT', '8000') + '/health', timeout=2)"]
CMD ["webhook-bridge"]
