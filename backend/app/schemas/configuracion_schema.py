from pydantic import BaseModel
from typing import Optional

# --- CONFIGURACIÓN DEL NEGOCIO ---
class ConfiguracionBase(BaseModel):
    nombre_negocio: str
    moneda_simbolo: str = "S/"

class ConfiguracionUpdate(ConfiguracionBase):
    pass

class ConfiguracionResponse(ConfiguracionBase):
    id: int
    logo_url: Optional[str] = None
    usuario_id: int

    class Config:
        from_attributes = True

# --- CAMBIO DE CONTRASEÑA ---
class ChangePassword(BaseModel):
    current_password: str
    new_password: str
    confirm_password: str

# --- ACTUALIZAR PERFIL ---
class PerfilUpdate(BaseModel):
    nombre: str
    email: str # (Opcional si permites cambiar email)