from sqlalchemy import Column, Integer, String, Boolean, Numeric, ForeignKey, Date
from sqlalchemy.orm import relationship
from app.db.base import Base

class Meta(Base):
    __tablename__ = "metas"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    monto_objetivo = Column(Numeric(15, 2), nullable=False)
    monto_ahorrado = Column(Numeric(15, 2), default=0.00)
    fecha_limite = Column(Date, nullable=True)
    bloqueado = Column(Boolean, default=True)
    
    usuario_id = Column(Integer, ForeignKey("usuarios.id"))

    # Relaciones
    usuario = relationship("Usuario", backref="metas")
    
    # --- NUEVA RELACIÓN ---
    # Esto permite acceder a meta.historial
    historial = relationship("MetaHistorial", back_populates="meta", cascade="all, delete-orphan")