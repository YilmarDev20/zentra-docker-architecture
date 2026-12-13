from sqlalchemy import Column, Integer, String, Numeric, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base

class Movimiento(Base):
    __tablename__ = "movimientos"

    id = Column(Integer, primary_key=True, index=True)
    tipo = Column(String, nullable=False) # 'INGRESO', 'GASTO'
    monto = Column(Numeric(15, 2), nullable=False)
    fecha = Column(DateTime(timezone=True), server_default=func.now())
    descripcion = Column(String, nullable=True)

    # Claves foráneas
    cuenta_id = Column(Integer, ForeignKey("cuentas.id"), nullable=False)
    categoria_id = Column(Integer, ForeignKey("categorias.id"), nullable=False)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)

    # Relaciones (Usamos strings para conectar con los otros archivos)
    cuenta = relationship("Cuenta", back_populates="movimientos")
    categoria = relationship("Categoria", back_populates="movimientos")
    usuario = relationship("Usuario", backref="movimientos")