from decimal import Decimal
from typing import Optional, List
from datetime import date, datetime
from pydantic import BaseModel

# --- PERSONA SCHEMAS ---
class PersonaBase(BaseModel):
    nombre: str
    telefono: Optional[str] = None
    tipo: str = "CLIENTE"

class PersonaCreate(PersonaBase):
    pass

# NUEVO: Para editar contactos
class PersonaUpdate(BaseModel):
    nombre: Optional[str] = None
    telefono: Optional[str] = None
    tipo: Optional[str] = None

class PersonaResponse(PersonaBase):
    id: int
    usuario_id: int
    class Config:
        from_attributes = True

# --- PRESTAMO SCHEMAS ---
class PrestamoBase(BaseModel):
    persona_id: int
    tipo: str # 'POR_COBRAR' | 'POR_PAGAR'
    descripcion: str
    monto_total: Decimal
    fecha_limite: Optional[date] = None

class PrestamoCreate(PrestamoBase):
    crear_movimiento: bool = False
    cuenta_id: Optional[int] = None
    categoria_id: Optional[int] = None

# NUEVO: Para cambiar estado (Anular / Reactivar)
class PrestamoEstadoUpdate(BaseModel):
    estado: str # 'ANULADO' | 'PENDIENTE'

# NUEVO: Para editar datos básicos del préstamo (si hiciera falta)
class PrestamoUpdate(BaseModel):
    descripcion: Optional[str] = None
    fecha_limite: Optional[date] = None

class AmortizacionCreate(BaseModel):
    monto: Decimal
    crear_movimiento: bool = False
    cuenta_id: Optional[int] = None
    categoria_id: Optional[int] = None 

class PrestamoResponse(PrestamoBase):
    id: int
    monto_pagado: Decimal
    estado: str
    fecha_creacion: datetime
    usuario_id: int
    persona: Optional[PersonaResponse] = None

    class Config:
        from_attributes = True