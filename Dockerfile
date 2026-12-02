# ── Stage 1: Python builder ──────────────────────────────────
FROM python:3.11-slim AS backend-builder

WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ── Stage 2: Final image ─────────────────────────────────────
FROM python:3.11-slim

# IBM Code Engine best-practices: non-root user
RUN useradd -m -u 1001 scoutiq
WORKDIR /app

COPY --from=backend-builder /install /usr/local
COPY backend/ ./backend/
COPY scripts/  ./scripts/

# Ensure agents package is importable from main.py
ENV PYTHONPATH=/app/backend
ENV PORT=8080

USER scoutiq

EXPOSE 8080

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8080", "--workers", "2"]
