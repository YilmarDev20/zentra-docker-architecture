from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from app.api import deps
from app.models.usuarios import Usuario
from app.schemas.configuracion_schema import ConfiguracionResponse, ConfiguracionUpdate, ChangePassword
from app.services import configuracion_service

router = APIRouter()

@router.get("/", response_model=ConfiguracionResponse)
def obtener_configuracion(db: Session = Depends(deps.get_db), current_user: Usuario = Depends(deps.get_current_user)):
    return configuracion_service.get_config(db=db, usuario_id=current_user.id)

@router.put("/", response_model=ConfiguracionResponse)
def actualizar_datos_negocio(data: ConfiguracionUpdate, db: Session = Depends(deps.get_db), current_user: Usuario = Depends(deps.get_current_user)):
    return configuracion_service.update_config(db=db, usuario_id=current_user.id, data=data)

@router.post("/logo", response_model=ConfiguracionResponse)
def subir_logo(file: UploadFile = File(...), db: Session = Depends(deps.get_db), current_user: Usuario = Depends(deps.get_current_user)):
    return configuracion_service.upload_logo(db=db, usuario_id=current_user.id, file=file)

@router.put("/password")
def cambiar_password(data: ChangePassword, db: Session = Depends(deps.get_db), current_user: Usuario = Depends(deps.get_current_user)):
    return configuracion_service.change_password(db=db, usuario_id=current_user.id, data=data)