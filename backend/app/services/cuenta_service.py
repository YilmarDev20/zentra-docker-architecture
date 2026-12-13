from sqlalchemy.orm import Session
from fastapi import HTTPException, status
# Modelos (Nuevas rutas)
from app.models.cuenta import Cuenta
from app.models.movimiento import Movimiento
# Schemas (Nuevas rutas)
from app.schemas.cuenta_schema import CuentaCreate

def get_cuentas_by_usuario(db: Session, usuario_id: int):
    # Devuelve TODAS (activas e inactivas) para poder gestionarlas en el frontend
    # Ordenadas: Primero las activas, luego por id
    return db.query(Cuenta).filter(Cuenta.usuario_id == usuario_id)\
        .order_by(Cuenta.estado.desc(), Cuenta.id.desc()).all()

def create_cuenta(db: Session, cuenta: CuentaCreate, usuario_id: int):
    db_cuenta = Cuenta(
        nombre=cuenta.nombre,
        tipo_cuenta=cuenta.tipo_cuenta,
        saldo_actual=cuenta.saldo_actual,
        moneda=cuenta.moneda,
        es_cuenta_espejo=cuenta.es_cuenta_espejo,
        icono=cuenta.icono, # Ya validamos que tu modelo tiene esto
        usuario_id=usuario_id,
        estado=True
    )
    db.add(db_cuenta)
    db.commit()
    db.refresh(db_cuenta)
    return db_cuenta

def update_cuenta(db: Session, cuenta_id: int, cuenta_in: CuentaCreate, usuario_id: int):
    db_cuenta = db.query(Cuenta).filter(Cuenta.id == cuenta_id, Cuenta.usuario_id == usuario_id).first()
    if not db_cuenta:
        raise HTTPException(status_code=404, detail="Cuenta no encontrada")
    
    db_cuenta.nombre = cuenta_in.nombre
    db_cuenta.tipo_cuenta = cuenta_in.tipo_cuenta
    db_cuenta.saldo_actual = cuenta_in.saldo_actual
    db_cuenta.moneda = cuenta_in.moneda
    db_cuenta.es_cuenta_espejo = cuenta_in.es_cuenta_espejo
    db_cuenta.icono = cuenta_in.icono
    
    db.commit()
    db.refresh(db_cuenta)
    return db_cuenta

def delete_cuenta_inteligente(db: Session, cuenta_id: int, usuario_id: int):
    """
    Si tiene movimientos -> Soft Delete (estado=False)
    Si NO tiene movimientos -> Hard Delete (borrado físico)
    """
    db_cuenta = db.query(Cuenta).filter(Cuenta.id == cuenta_id, Cuenta.usuario_id == usuario_id).first()
    if not db_cuenta:
        raise HTTPException(status_code=404, detail="Cuenta no encontrada")

    # Verificar si tiene movimientos asociados
    tiene_movimientos = db.query(Movimiento).filter(Movimiento.cuenta_id == cuenta_id).count() > 0

    if tiene_movimientos:
        # SOFT DELETE (Desactivar)
        db_cuenta.estado = False
        db.commit()
        db.refresh(db_cuenta)
        return {"mensaje": "Cuenta archivada porque tiene historial", "tipo": "SOFT"}
    else:
        # HARD DELETE (Eliminar definitivamente)
        db.delete(db_cuenta)
        db.commit()
        return {"mensaje": "Cuenta eliminada permanentemente", "tipo": "HARD"}

def reactivar_cuenta(db: Session, cuenta_id: int, usuario_id: int):
    db_cuenta = db.query(Cuenta).filter(Cuenta.id == cuenta_id, Cuenta.usuario_id == usuario_id).first()
    if not db_cuenta:
        raise HTTPException(status_code=404, detail="Cuenta no encontrada")
    
    db_cuenta.estado = True
    db.commit()
    db.refresh(db_cuenta)
    return db_cuenta