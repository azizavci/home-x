# ── Stage 1: Build React frontend ──────────────────────────────────────────
FROM node:20-alpine AS frontend-builder

WORKDIR /app/frontend

COPY frontend/package*.json ./
RUN npm ci

COPY frontend/ ./
# vite.config.js outputs to ../backend/static → /app/backend/static
RUN npm run build


# ── Stage 2: Python / Flask backend ────────────────────────────────────────
FROM python:3.11-slim

WORKDIR /app/backend

# Install Python dependencies
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend source
COPY backend/ ./

# Copy built frontend (from stage 1) into static/
COPY --from=frontend-builder /app/backend/static ./static

EXPOSE 5000

CMD ["python", "app.py"]
