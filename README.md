# Zentra - Docker Compose Architecture

Arquitectura contenerizada para Zentra (FastAPI + React + PostgreSQL) desplegada con Docker y Docker Compose.

## Estructura
- `docker-compose.yml`: Orquestacion de servicios (`backend` y `frontend`), red interna y volumenes.
- `nginx/default.conf`: Reverse proxy hacia `http://backend:8000` y servidor de estaticos SPA.
- `backend/Dockerfile`: Imagen `python:3.12-slim` optimizada con cache de capas.
- `.env.example`: Plantilla de variables de entorno sin credenciales.

## Despliegue
1. `cp .env.example .env`
2. `docker compose up -d --build`
3. `docker compose ps`
