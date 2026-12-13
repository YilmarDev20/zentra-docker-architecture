from sqlalchemy import Column, Integer, String, Boolean, Numeric, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base # Asegúrate que este import apunte a tu DeclarativeBase

class Cuenta(Base):
    __tablename__ = "cuentas"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    tipo_cuenta = Column(String, nullable=False)
    saldo_actual = Column(Numeric(15, 2), default=0.00)
    moneda = Column(String, default="PEN")
    es_cuenta_espejo = Column(Boolean, default=True)
    icono = Column(String, nullable=True)
    estado = Column(Boolean, default=True)

    usuario_id = Column(Integer, ForeignKey("usuarios.id"))
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now())

    # Relaciones (Usamos Strings para evitar imports circulares)
    usuario = relationship("Usuario", backref="cuentas")
    # 'movimientos' se define en la clase Movimiento con backref o aquí
    movimientos = relationship("Movimiento", back_populates="cuenta", cascade="all, delete-orphan")