# Zentra - Docker Compose Architecture

Arquitectura contenerizada y endurecida en producción para el sistema **Zentra**.

## Servicios Orquestados (Red aislada `zentra_net`)
- **`backend` (`zentra-api`)**: API REST en FastAPI (`python:3.12-slim`) ejecutándose como usuario sin privilegios (`appuser`, UID 1001) en el puerto interno `8000` (`limit: 180M`), con `healthcheck` activo, volumen multimedia (`./static_data:/app/static`) y conexión a PostgreSQL vía `host.docker.internal`.
- **`frontend` (`zentra-web`)**: Interfaz web en React SPA servida con `nginx:alpine` en el puerto `81` (`limit: 48M`), con proxy inverso interno hacia `backend:8000`, compresión `gzip`, caché en `/assets/` y bloqueo de archivos ocultos.

## Buenas Prácticas Aplicadas
1. **Aislamiento de Red:** Los contenedores operan en `zentra_net` y `zentra-api` no expone puertos al host.
2. **Principio de Menor Privilegio:** El contenedor de FastAPI corre como `appuser` (no-root).
3. **Control de Recursos (FinOps):** Límites explícitos de RAM (`180M` API, `48M` Web) calibrados para VPS de 1 GB.
4. **Optimización de Build y Web:** Archivo `.dockerignore` en `backend/` y compresión `gzip` + caché estática en Nginx.
