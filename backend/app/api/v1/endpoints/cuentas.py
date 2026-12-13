from typing import List, Any
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.api import deps
from app.schemas.cuenta_schema import CuentaCreate, CuentaResponse
from app.services import cuenta_service
from app.models.usuarios import Usuario

router = APIRouter()

@router.get("/", response_model=List[CuentaResponse])
def listar_mis_cuentas(
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    return cuenta_service.get_cuentas_by_usuario(db=db, usuario_id=current_user.id)

@router.post("/", response_model=CuentaResponse, status_code=status.HTTP_201_CREATED)
def crear_nueva_cuenta(
    cuenta_in: CuentaCreate,
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    return cuenta_service.create_cuenta(db=db, cuenta=cuenta_in, usuario_id=current_user.id)

@router.put("/{cuenta_id}", response_model=CuentaResponse)
def actualizar_cuenta(
    cuenta_id: int,
    cuenta_in: CuentaCreate,
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    return cuenta_service.update_cuenta(db=db, cuenta_id=cuenta_id, cuenta_in=cuenta_in, usuario_id=current_user.id)

@router.delete("/{cuenta_id}")
def eliminar_cuenta(
    cuenta_id: int,
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    """
    Detecta automáticamente si debe archivar (soft) o borrar (hard).
    Devuelve un JSON indicando qué pasó.
    """
    return cuenta_service.delete_cuenta_inteligente(db=db, cuenta_id=cuenta_id, usuario_id=current_user.id)

@router.patch("/{cuenta_id}/reactivar", response_model=CuentaResponse)
def reactivar_cuenta(
    cuenta_id: int,
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    """
    Revive una cuenta que estaba archivada (estado=False -> True)
    """
    return cuenta_service.reactivar_cuenta(db=db, cuenta_id=cuenta_id, usuario_id=current_user.id)