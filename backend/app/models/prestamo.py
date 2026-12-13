from sqlalchemy import Column, Integer, String, Boolean, Numeric, ForeignKey, Date, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base

# --- TABLA 1: PERSONAS (Contactos) ---
class Persona(Base):
    __tablename__ = "personas"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(150), nullable=False) # "Tía María", "Bodega El Sol"
    telefono = Column(String(50), nullable=True)
    tipo = Column(String(50), default="CLIENTE") # CLIENTE, FAMILIA, OTRO
    
    # Vinculamos al usuario dueño de este contacto
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    
    # Relación con sus préstamos
    prestamos = relationship("Prestamo", back_populates="persona", cascade="all, delete-orphan")


# --- TABLA 2: PRESTAMOS (El Cuaderno) ---
class Prestamo(Base):
    __tablename__ = "prestamos"

    id = Column(Integer, primary_key=True, index=True)
    
    # Relaciones
    persona_id = Column(Integer, ForeignKey("personas.id"), nullable=False)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)

    # Datos del Préstamo
    tipo = Column(String(20), nullable=False) # 'POR_COBRAR' (Me deben) | 'POR_PAGAR' (Yo debo)
    descripcion = Column(String(200), nullable=True) # "Fiado de Zapatillas"
    
    # Dinero
    monto_total = Column(Numeric(15, 2), nullable=False)
    monto_pagado = Column(Numeric(15, 2), default=0.00) # Cuánto han devuelto
    
    estado = Column(String(20), default="PENDIENTE") # PENDIENTE, PAGADO, ANULADO
    
    fecha_limite = Column(Date, nullable=True)
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now())

    # Relaciones
    persona = relationship("Persona", back_populates="prestamos")
    usuario = relationship("Usuario")