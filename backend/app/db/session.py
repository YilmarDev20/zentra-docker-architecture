from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# Crear el motor de conexión
# (pool_pre_ping=True ayuda a reconectar si la BD se cierra)
engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)

# Crear la fábrica de sesiones (SessionLocal)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)