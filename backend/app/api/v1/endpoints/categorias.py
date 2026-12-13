from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.api import deps
from app.schemas.categoria_schema import CategoriaCreate, CategoriaResponse
from app.services import categoria_service
from app.models.usuarios import Usuario

router = APIRouter()

@router.get("/", response_model=List[CategoriaResponse])
def listar_categorias(
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    return categoria_service.get_categorias_by_usuario(db=db, usuario_id=current_user.id)

@router.post("/", response_model=CategoriaResponse, status_code=status.HTTP_201_CREATED)
def crear_categoria(
    categoria: CategoriaCreate,
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    return categoria_service.create_categoria(db=db, categoria=categoria, usuario_id=current_user.id)

@router.put("/{cat_id}", response_model=CategoriaResponse)
def actualizar_categoria(
    cat_id: int,
    categoria: CategoriaCreate,
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    return categoria_service.update_categoria(db=db, cat_id=cat_id, cat_in=categoria, usuario_id=current_user.id)

@router.delete("/{cat_id}")
def eliminar_categoria(
    cat_id: int,
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user) # <--- ¡ESTO ES VITAL!
):
    return categoria_service.delete_categoria_inteligente(db=db, cat_id=cat_id, usuario_id=current_user.id)

@router.patch("/{cat_id}/reactivar", response_model=CategoriaResponse)
def reactivar_categoria(
    cat_id: int,
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    return categoria_service.reactivar_categoria(db=db, cat_id=cat_id, usuario_id=current_user.id)