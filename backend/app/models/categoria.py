from sqlalchemy import Column, Integer, String, Boolean, Numeric, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base

class Categoria(Base):
    __tablename__ = "categorias"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    tipo = Column(String, nullable=False) # 'INGRESO', 'GASTO'
    presupuesto_mensual = Column(Numeric(15, 2), nullable=True)
    color_hex = Column(String, default="#CCCCCC")
    icono = Column(String, nullable=True)
    
    usuario_id = Column(Integer, ForeignKey("usuarios.id"))
    estado = Column(Boolean, default=True)

    # Relaciones
    usuario = relationship("Usuario", backref="categorias")
    movimientos = relationship("Movimiento", back_populates="categoria")