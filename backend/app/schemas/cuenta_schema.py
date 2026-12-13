from decimal import Decimal
from typing import Optional
from pydantic import BaseModel

class CuentaBase(BaseModel):
    nombre: str
    tipo_cuenta: str 
    saldo_actual: Decimal
    moneda: str
    es_cuenta_espejo: bool = True
    icono: Optional[str] = None
    estado: bool = True

class CuentaCreate(CuentaBase):
    pass

class CuentaResponse(CuentaBase):
    id: int
    usuario_id: int
    
    class Config:
        from_attributes = True