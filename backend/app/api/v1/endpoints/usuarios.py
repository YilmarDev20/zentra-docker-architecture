from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api import deps
from app.models.usuarios import Usuario
from app.schemas.usuario_schema import UsuarioCreate, UsuarioResponse
from app.services import usuario_service

router = APIRouter()

# --- 1. ESTE ES EL ENDPOINT QUE TE FALTA (EL 404) ---
@router.get("/me", response_model=UsuarioResponse)
def read_user_me(current_user: Usuario = Depends(deps.get_current_user)):
    """
    Obtiene los datos del usuario logueado actualmente.
    El frontend llama a esto justo después del login.
    """
    return current_user

# --- Rutas Existentes ---
@router.get("/", response_model=List[UsuarioResponse])
def read_users(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: Usuario = Depends(deps.get_current_user)
):
    users = usuario_service.get_users(db, skip=skip, limit=limit)
    return users

@router.post("/", response_model=UsuarioResponse)
def create_user(
    user: UsuarioCreate, 
    db: Session = Depends(deps.get_db)
):
    db_user = usuario_service.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="El email ya está registrado")
    return usuario_service.create_user(db=db, user=user)