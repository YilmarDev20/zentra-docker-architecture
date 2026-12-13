from typing import List, Any
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.api import deps
from app.schemas.movimiento_schema import MovimientoCreate, MovimientoResponse
from app.services import movimiento_service
from app.models.usuarios import Usuario

router = APIRouter()

@router.get("/", response_model=List[MovimientoResponse])
def listar_movimientos(
    limit: int = 50,
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    return movimiento_service.get_movimientos_by_usuario(db=db, usuario_id=current_user.id, limit=limit)

@router.post("", status_code=status.HTTP_201_CREATED)
def crear_movimiento(
    movimiento: MovimientoCreate,
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
) -> Any:
    return movimiento_service.create_movimiento(db=db, mov=movimiento, usuario_id=current_user.id)

@router.delete("/{mov_id}")
def eliminar_movimiento(
    mov_id: int,
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    return movimiento_service.delete_movimiento(db=db, mov_id=mov_id, usuario_id=current_user.id)