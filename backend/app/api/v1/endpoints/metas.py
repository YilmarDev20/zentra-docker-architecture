from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.api import deps
from app.schemas.meta_schema import MetaCreate, MetaResponse, MetaOperacion, MetaUpdate, MetaHistorialResponse
from app.services import meta_service
from app.models.usuarios import Usuario

router = APIRouter()

@router.get("/", response_model=List[MetaResponse])
def listar_metas(
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    return meta_service.get_metas_by_usuario(db=db, usuario_id=current_user.id)

@router.post("/", response_model=MetaResponse, status_code=status.HTTP_201_CREATED)
def crear_meta(
    meta: MetaCreate,
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    return meta_service.create_meta(db=db, meta=meta, usuario_id=current_user.id)

@router.delete("/{meta_id}")
def eliminar_meta(
    meta_id: int,
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    return meta_service.delete_meta(db=db, meta_id=meta_id, usuario_id=current_user.id)

# --- RUTAS DE OPERACIÓN ---

@router.post("/{meta_id}/abonar", response_model=MetaResponse)
def abonar_a_meta(
    meta_id: int,
    operacion: MetaOperacion, # Recibe { cuenta_id, monto }
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    return meta_service.abonar_meta(
        db=db, 
        meta_id=meta_id, 
        cuenta_id=operacion.cuenta_id, 
        monto=operacion.monto, 
        usuario_id=current_user.id
    )

@router.post("/{meta_id}/retirar", response_model=MetaResponse)
def retirar_de_meta(
    meta_id: int,
    operacion: MetaOperacion, # Recibe { cuenta_id, monto }
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    return meta_service.retirar_meta(
        db=db, 
        meta_id=meta_id, 
        cuenta_id=operacion.cuenta_id, 
        monto=operacion.monto, 
        usuario_id=current_user.id
    )

@router.put("/{meta_id}", response_model=MetaResponse)
def actualizar_meta(
    meta_id: int,
    meta_in: MetaUpdate,
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    return meta_service.update_meta(db=db, meta_id=meta_id, meta_in=meta_in, usuario_id=current_user.id)

# --- NUEVO ENDPOINT ---
@router.get("/{meta_id}/historial", response_model=List[MetaHistorialResponse])
def ver_historial_meta(
    meta_id: int,
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    """
    Obtiene la bitácora de movimientos (abonos/retiros) de una meta específica.
    """
    return meta_service.get_historial(db=db, meta_id=meta_id, usuario_id=current_user.id)