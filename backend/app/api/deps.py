from typing import Generator, Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from sqlalchemy.orm import Session

# Importaciones de tu propio proyecto
from app.core import security
from app.core.config import settings
from app.db.session import SessionLocal
from app.models.usuarios import Usuario

# 1. Configuración de OAuth2 (La ruta debe coincidir con tu endpoint de login)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/login/access-token")

# 2. Dependencia para obtener la Base de Datos
def get_db() -> Generator:
    try:
        db = SessionLocal()
        yield db
    finally:
        db.close()

# 3. Dependencia para obtener el Usuario Actual (Protección de Rutas)
def get_current_user(
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme)
) -> Usuario:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudieron validar las credenciales",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        # A. Decodificar el Token usando tu CLAVE SECRETA
        payload = jwt.decode(token, security.SECRET_KEY, algorithms=[security.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    # B. Buscar si el usuario realmente existe en la BD
    user = db.query(Usuario).filter(Usuario.id == int(user_id)).first()
    if user is None:
        raise credentials_exception
        
    return user