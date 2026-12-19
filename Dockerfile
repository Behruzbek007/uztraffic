# OQIM AI — bitta konteyner: FastAPI server + React build
# docker build -t oqim-ai . && docker run -p 8000:8000 oqim-ai

# 1) Jonli xarita uchun ko'chalar kataklari (repodagi OSM grafigidan, yuklab olishsiz)
FROM python:3.12-slim AS tiles
WORKDIR /app
RUN pip install --no-cache-dir "osmnx>=2.0"
COPY scripts/build_city_tiles.py scripts/
COPY data/city_roads.graphml data/
RUN mkdir -p frontend/public \
 && python scripts/build_city_tiles.py --graphml data/city_roads.graphml

# 2) React build
FROM node:20-slim AS web
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
COPY --from=tiles /app/frontend/public/city ./public/city
RUN npm run build

# 3) Server (osmnx va test kutubxonalarisiz)
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 TZ=Asia/Tashkent
WORKDIR /app
COPY requirements.txt .
RUN grep -vE '^(osmnx|pytest|pytest-asyncio|httpx)\b' requirements.txt > requirements-server.txt \
 && pip install --no-cache-dir -r requirements-server.txt \
 && useradd --create-home --uid 10001 oqim
COPY config.yaml run.py ./
COPY src/ src/
COPY data/roads.json data/dqn_weights.npz data/
COPY --from=web /app/frontend/dist frontend/dist
USER oqim
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=4)"
CMD ["python", "run.py"]
