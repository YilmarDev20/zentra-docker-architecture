from decimal import Decimal
from typing import Optional
from datetime import datetime
from pydantic import BaseModel

class MovimientoBase(BaseModel):
    tipo: str # 'INGRESO' o 'GASTO'
    monto: Decimal
    descripcion: Optional[str] = None
    fecha: datetime
    
    # Solo recibimos IDs al crear
    cuenta_id: int
    categoria_id: int

class MovimientoCreate(MovimientoBase):
    pass

class MovimientoResponse(MovimientoBase):
    id: int
    usuario_id: int
    
    # Campos opcionales para mostrar nombres en el frontend sin hacer otro fetch
    nombre_cuenta: Optional[str] = None
    nombre_categoria: Optional[str] = None
    
    class Config:
        from_attributes = True