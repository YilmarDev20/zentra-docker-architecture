from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

# 1. IMPORTAMOS EL SCHEMA DE CONFIGURACIÓN (Vital para anidar datos)
# Nota: Si te da error de importación circular, avísame, pero no debería.
from app.schemas.configuracion_schema import ConfiguracionResponse 

# Clase base (campos comunes)
class UsuarioBase(BaseModel):
    nombre: str
    email: EmailStr
    rol: Optional[str] = "MIEMBRO"

# Esto es lo que recibimos al CREAR un usuario
class UsuarioCreate(UsuarioBase):
    password: str

# Esto es lo que RESPONDEMOS al frontend
class UsuarioResponse(UsuarioBase):
    id: int
    fecha_creacion: datetime
    estado: bool

    # --- 2. AQUÍ ESTABA EL PROBLEMA ---
    # Agregamos este campo para que el backend envíe la configuración junto con el usuario
    configuracion: Optional[ConfiguracionResponse] = None 

    class Config:
        from_attributes = True