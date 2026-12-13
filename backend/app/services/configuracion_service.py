import os
import shutil
from sqlalchemy.orm import Session
from fastapi import UploadFile, HTTPException, status
from app.models.configuracion import Configuracion
from app.models.usuarios import Usuario
from app.core.security import get_password_hash, verify_password
from app.schemas.configuracion_schema import ConfiguracionUpdate, ChangePassword

# --- OBTENER O CREAR CONFIGURACIÓN ---
def get_config(db: Session, usuario_id: int):
    config = db.query(Configuracion).filter(Configuracion.usuario_id == usuario_id).first()
    if not config:
        # Si es la primera vez, creamos una por defecto
        config = Configuracion(usuario_id=usuario_id, nombre_negocio="Mi Negocio Zentra")
        db.add(config)
        db.commit()
        db.refresh(config)
    return config

# --- ACTUALIZAR DATOS NEGOCIO ---
def update_config(db: Session, usuario_id: int, data: ConfiguracionUpdate):
    config = get_config(db, usuario_id)
    config.nombre_negocio = data.nombre_negocio
    config.moneda_simbolo = data.moneda_simbolo
    db.commit()
    db.refresh(config)
    return config

# --- SUBIR LOGO (MANEJO DE ARCHIVOS) ---
def upload_logo(db: Session, usuario_id: int, file: UploadFile):
    # 1. Crear directorio si no existe
    UPLOAD_DIR = "static/logos"
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    
    # 2. Generar nombre único (ej: logo_usuario_1.png)
    file_extension = file.filename.split(".")[-1]
    filename = f"logo_user_{usuario_id}.{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    # 3. Guardar el archivo físico
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # 4. Actualizar BD con la URL pública
    # En producción, esto sería una URL de S3 o similar.
    # Aquí usamos la ruta relativa que servirá FastAPI.
    public_url = f"/static/logos/{filename}"
    
    config = get_config(db, usuario_id)
    config.logo_url = public_url
    db.commit()
    db.refresh(config)
    return config

# --- CAMBIAR CONTRASEÑA ---
def change_password(db: Session, usuario_id: int, data: ChangePassword):
    user = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    
    # 1. Verificar contraseña actual
    if not verify_password(data.current_password, user.password_hash):
        raise HTTPException(status_code=400, detail="La contraseña actual es incorrecta")
    
    # 2. Verificar coincidencia
    if data.new_password != data.confirm_password:
        raise HTTPException(status_code=400, detail="Las nuevas contraseñas no coinciden")
        
    # 3. Guardar nueva
    user.password_hash = get_password_hash(data.new_password)
    db.commit()
    return {"mensaje": "Contraseña actualizada correctamente"}