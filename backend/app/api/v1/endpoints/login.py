from datetime import timedelta
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.api import deps
from app.core import security
from app.services import usuario_service

router = APIRouter()

@router.post("/access-token")
def login_access_token(
    db: Session = Depends(deps.get_db),
    form_data: OAuth2PasswordRequestForm = Depends()
) -> Any:
    """
    OAuth2 compatible token login, get an access token for future requests.
    """
    # 1. Buscamos al usuario por email
    user = usuario_service.get_user_by_email(db, email=form_data.username)
    
    # 2. Verificamos si existe y si la contraseña coincide
    if not user or not security.verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email o contraseña incorrectos",
        )
    
    # 3. Si todo ok, creamos el Token
    access_token_expires = timedelta(minutes=security.ACCESS_TOKEN_EXPIRE_MINUTES)
    token = security.create_access_token(
        data={"sub": str(user.id), "rol": user.rol}, # Guardamos ID y Rol en el token
        expires_delta=access_token_expires,
    )
    
    # 4. Entregamos el Token al usuario
    return {
        "access_token": token,
        "token_type": "bearer",
    }