import bcrypt
from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import jwt

# Configuración de Seguridad
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
SECRET_KEY = "MI_SECRETO_SUPER_SEGURO_ZENTRA_2026" 

# --- Parte 1: Manejo de Contraseñas (Directo con bcrypt) ---

def get_password_hash(password: str) -> str:
    """Transforma el texto plano en un hash seguro"""
    # Convertimos el string a bytes
    pwd_bytes = password.encode('utf-8')
    # Generamos la sal (salt) y el hash
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(pwd_bytes, salt)
    # Devolvemos como string para guardar en la BD
    return hashed_password.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica si la contraseña coincide con el hash guardado"""
    password_byte = plain_password.encode('utf-8')
    hashed_byte = hashed_password.encode('utf-8')
    return bcrypt.checkpw(password_byte, hashed_byte)

# --- Parte 2: Tokens JWT ---

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        # Se actualizó a la variable para respetar los 30 minutos
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt