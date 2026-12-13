from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, Field

# --- BASE ---
class RecurrenteBase(BaseModel):
    descripcion: str
    monto_estimado: Decimal
    dia_generacion: int = Field(..., ge=1, le=31)
    categoria_id: int
    cuenta_origen_id: Optional[int] = None
    comentario: Optional[str] = None # <--- NUEVO CAMPO
    activo: bool = True

# --- CREATE ---
class RecurrenteCreate(RecurrenteBase):
    pass

# --- UPDATE ---
class RecurrenteUpdate(BaseModel):
    descripcion: Optional[str] = None
    monto_estimado: Optional[Decimal] = None
    dia_generacion: Optional[int] = Field(None, ge=1, le=31)
    categoria_id: Optional[int] = None
    cuenta_origen_id: Optional[int] = None
    comentario: Optional[str] = None # <--- NUEVO CAMPO
    activo: Optional[bool] = None

# --- RESPONSE ---
class RecurrenteResponse(RecurrenteBase):
    id: int
    usuario_id: int
    
    class Config:
        from_attributes = True