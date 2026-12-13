from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.api import deps
from app.schemas.recurrente_schema import RecurrenteCreate, RecurrenteUpdate, RecurrenteResponse
from app.services import recurrente_service
from app.models.usuarios import Usuario

router = APIRouter()

@router.get("/", response_model=List[RecurrenteResponse])
def listar_recurrentes(
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    return recurrente_service.get_all(db=db, usuario_id=current_user.id)

@router.post("/", response_model=RecurrenteResponse, status_code=status.HTTP_201_CREATED)
def crear_recurrente(
    item: RecurrenteCreate,
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    return recurrente_service.create(db=db, obj_in=item, usuario_id=current_user.id)

@router.put("/{id}", response_model=RecurrenteResponse)
def actualizar_recurrente(
    id: int,
    item: RecurrenteUpdate,
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    return recurrente_service.update(db=db, id=id, obj_in=item, usuario_id=current_user.id)

@router.delete("/{id}")
def eliminar_recurrente(
    id: int,
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    return recurrente_service.delete(db=db, id=id, usuario_id=current_user.id)

# ... imports ...

@router.get("/{id}/estado_mes", status_code=200)
def verificar_pago_mes(
    id: int,
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    return recurrente_service.verificar_estado_pago(db=db, recurrente_id=id, usuario_id=current_user.id)    