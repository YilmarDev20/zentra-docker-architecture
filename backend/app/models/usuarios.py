from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import relationship # <--- ASEGÚRATE DE IMPORTAR ESTO
from sqlalchemy.sql import func
from app.db.base import Base

class Usuario(Base):
    __tablename__ = "usuarios"

    # ... (Tus columnas existentes ID, nombre, email, etc. NO LAS BORRES)
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    rol = Column(String, default="MIEMBRO")
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now())
    estado = Column(Boolean, default=True)

    # --- NUEVA RELACIÓN ---
    # Un usuario tiene UNA configuración. 'uselist=False' hace que sea 1 a 1.
    configuracion = relationship("Configuracion", back_populates="usuario", uselist=False, cascade="all, delete-orphan")
    
    # Tus otras relaciones (cuentas, metas, etc.) siguen igual...
    # cuentas = relationship("Cuenta", backref="usuario") ...