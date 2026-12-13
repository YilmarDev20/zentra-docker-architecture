from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base

class Configuracion(Base):
    __tablename__ = "configuracion"

    id = Column(Integer, primary_key=True, index=True)
    
    # Datos del Negocio
    nombre_negocio = Column(String(150), default="Mi Negocio")
    logo_url = Column(String(255), nullable=True) # Guardaremos la ruta: "/static/logos/mi_logo.png"
    moneda_simbolo = Column(String(10), default="S/")
    
    # Relación con el Usuario (Dueño)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), unique=True, nullable=False)
    
    fecha_actualizacion = Column(DateTime(timezone=True), onupdate=func.now())

    # Relación inversa
    usuario = relationship("Usuario", back_populates="configuracion")