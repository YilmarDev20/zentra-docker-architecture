from sqlalchemy.orm import Session
from app.models.usuarios import Usuario
from app.schemas.usuario_schema import UsuarioCreate
from app.core.security import get_password_hash

def get_user_by_email(db: Session, email: str):
    # Equivalente a: return repository.findByEmail(email);
    return db.query(Usuario).filter(Usuario.email == email).first()

def create_user(db: Session, user: UsuarioCreate):
    # 1. Encriptar la contraseña
    hashed_password = get_password_hash(user.password)
    
    # 2. Crear la instancia del Modelo (Entity)
    db_user = Usuario(
        nombre=user.nombre,
        email=user.email,
        password_hash=hashed_password,
        rol=user.rol or "MIEMBRO"
    )
    
    # 3. Guardar en BD (Persist)
    db.add(db_user)
    db.commit()
    
    # 4. Refrescar para obtener el ID generado (y fechas automáticas)
    db.refresh(db_user)
    return db_user