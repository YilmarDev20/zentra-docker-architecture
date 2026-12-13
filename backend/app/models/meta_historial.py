from sqlalchemy import Column, Integer, String, Numeric, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base

class MetaHistorial(Base):
    __tablename__ = "meta_historial"

    id = Column(Integer, primary_key=True, index=True)
    
    # Vínculos
    meta_id = Column(Integer, ForeignKey("metas.id"), nullable=False)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    
    # Datos del Movimiento
    tipo = Column(String, nullable=False)  # 'ABONO' o 'RETIRO'
    monto = Column(Numeric(15, 2), nullable=False)
    fecha = Column(DateTime(timezone=True), server_default=func.now())
    nota = Column(String, nullable=True)   # Ej: "Ahorro semanal" o "Emergencia médica"

    # Relaciones (Para poder acceder a los datos del usuario al listar)
    usuario = relationship("Usuario")
    meta = relationship("Meta", back_populates="historial")