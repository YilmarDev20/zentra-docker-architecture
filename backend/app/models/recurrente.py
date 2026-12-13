from sqlalchemy import Column, Integer, String, Boolean, Numeric, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base

class Recurrente(Base):
    __tablename__ = "recurrentes"

    id = Column(Integer, primary_key=True, index=True)
    descripcion = Column(String(200), nullable=False)
    monto_estimado = Column(Numeric(15, 2), nullable=False)
    dia_generacion = Column(Integer, nullable=False) # Día del mes (1-31)
    comentario = Column(String(500), nullable=True) # <--- NUEVO CAMPO PARA EL CÓDIGO
    activo = Column(Boolean, default=True)

    # --- RELACIONES ---
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    categoria_id = Column(Integer, ForeignKey("categorias.id"), nullable=False)
    cuenta_origen_id = Column(Integer, ForeignKey("cuentas.id"), nullable=True)

    usuario = relationship("Usuario", backref="recurrentes")
    categoria = relationship("Categoria")
    cuenta = relationship("Cuenta")