from decimal import Decimal
from typing import Optional
from pydantic import BaseModel

class CategoriaBase(BaseModel):
    nombre: str
    tipo: str # 'INGRESO' o 'GASTO'
    presupuesto_mensual: Optional[Decimal] = 0
    color_hex: Optional[str] = "#CCCCCC"
    icono: Optional[str] = None
    estado: bool = True

class CategoriaCreate(CategoriaBase):
    pass

class CategoriaResponse(CategoriaBase):
    id: int
    usuario_id: int
    
    # --- NUEVO CAMPO: Para la barrita en el Frontend ---
    gasto_actual: Optional[Decimal] = Decimal('0.00')
    
    class Config:
        from_attributes = True