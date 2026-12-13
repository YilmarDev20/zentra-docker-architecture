from decimal import Decimal
from typing import Optional
from datetime import date
from pydantic import BaseModel
from datetime import date, datetime # <--- OJO: Importar datetime

# --- BASE ---
class MetaBase(BaseModel):
    nombre: str
    monto_objetivo: Decimal
    fecha_limite: Optional[date] = None
    bloqueado: bool = True

# --- CREATE ---
class MetaCreate(MetaBase):
    pass

# --- UPDATE (ESTO FALTABA) ---
class MetaUpdate(BaseModel):
    nombre: Optional[str] = None
    monto_objetivo: Optional[Decimal] = None
    fecha_limite: Optional[date] = None
    # No permitimos editar monto_ahorrado ni usuario_id aquí

# --- SCHEMAS PARA EL HISTORIAL ---

class MetaHistorialResponse(BaseModel):
    id: int
    tipo: str       # 'ABONO' o 'RETIRO'
    monto: Decimal
    fecha: datetime
    nota: Optional[str] = None
    usuario_id: int
    # Opcional: Si quieres enviar el nombre del usuario directamente
    # usuario_nombre: str 

    class Config:
        from_attributes = True

# --- PARA ABONAR/RETIRAR DINERO ---
class MetaOperacion(BaseModel):
    cuenta_id: int
    monto: Decimal

# --- RESPONSE ---
class MetaResponse(MetaBase):
    id: int
    monto_ahorrado: Decimal
    usuario_id: int
    
    class Config:
        from_attributes = True

