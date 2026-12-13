import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# 1. IMPORTAMOS TODOS LOS ROUTERS
from app.api.v1.endpoints import (
    usuarios, login, cuentas, categorias, movimientos, 
    reportes, metas, recurrentes, prestamos, configuracion
)
from app.db.session import engine
from app.db.base import Base

# --- CREAR CARPETAS SI NO EXISTEN (Prevención de errores) ---
static_dir = "static/logos"
os.makedirs(static_dir, exist_ok=True)

# Crear tablas si no existen
Base.metadata.create_all(bind=engine)

app = FastAPI(title="ZENTRA API", version="1.0.0")

# --- SERVIR ARCHIVOS ESTÁTICOS ---
app.mount("/static", StaticFiles(directory="static"), name="static")

# Configuración CORS
origins = [
    "http://localhost:5173", 
    "http://127.0.0.1:5173",
    "http://159.89.54.99",
    "http://159.89.54.99:81"  # <-- IMPORTANTE: Agregado el puerto 81 de Nginx
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 2. REGISTRO DE RUTAS ---
app.include_router(usuarios.router, prefix="/api/v1/usuarios", tags=["Usuarios"])
app.include_router(login.router, prefix="/api/v1/login", tags=["Auth"])
app.include_router(cuentas.router, prefix="/api/v1/cuentas", tags=["Cuentas"])
app.include_router(categorias.router, prefix="/api/v1/categorias", tags=["Categorías"])
app.include_router(movimientos.router, prefix="/api/v1/movimientos", tags=["Movimientos"])
app.include_router(reportes.router, prefix="/api/v1/reportes", tags=["Reportes"])
app.include_router(metas.router, prefix="/api/v1/metas", tags=["Metas"])
app.include_router(recurrentes.router, prefix="/api/v1/recurrentes", tags=["Recurrentes"])
app.include_router(prestamos.router, prefix="/api/v1/prestamos", tags=["Préstamos"])
app.include_router(configuracion.router, prefix="/api/v1/configuracion", tags=["Configuración"])

@app.get("/")
def read_root():
    return {"mensaje": "ZENTRA Backend Operativo 🚀"}