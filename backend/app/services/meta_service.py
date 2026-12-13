from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.meta import Meta
from app.models.cuenta import Cuenta
from app.schemas.meta_schema import MetaCreate, MetaUpdate
from app.models.meta_historial import MetaHistorial # <--- IMPORTAR NUEVO MODELO

def get_metas_by_usuario(db: Session, usuario_id: int):
    return db.query(Meta).filter(Meta.usuario_id == usuario_id).all()

def create_meta(db: Session, meta: MetaCreate, usuario_id: int):
    db_meta = Meta(
        nombre=meta.nombre,
        monto_objetivo=meta.monto_objetivo,
        monto_ahorrado=0, # Empieza vacía
        fecha_limite=meta.fecha_limite,
        bloqueado=meta.bloqueado,
        usuario_id=usuario_id
    )
    db.add(db_meta)
    db.commit()
    db.refresh(db_meta)
    return db_meta

def delete_meta(db: Session, meta_id: int, usuario_id: int):
    # Solo permitir borrar si ya sacó el dinero (monto_ahorrado == 0)
    db_meta = db.query(Meta).filter(Meta.id == meta_id, Meta.usuario_id == usuario_id).first()
    if not db_meta:
        raise HTTPException(status_code=404, detail="Meta no encontrada")
    
    if db_meta.monto_ahorrado > 0:
        raise HTTPException(status_code=400, detail="No puedes eliminar una meta con dinero. Retíralo primero.")

    db.delete(db_meta)
    db.commit()
    return {"mensaje": "Meta eliminada correctamente"}

# --- LÓGICA TRANSACCIONAL: ABONAR (Actualizada) ---
def abonar_meta(db: Session, meta_id: int, cuenta_id: int, monto: float, usuario_id: int):
    # 1. Buscar Meta
    meta = db.query(Meta).filter(Meta.id == meta_id, Meta.usuario_id == usuario_id).first()
    if not meta:
        raise HTTPException(status_code=404, detail="Meta no encontrada")
    
    # 2. Buscar Cuenta Origen
    cuenta = db.query(Cuenta).filter(Cuenta.id == cuenta_id, Cuenta.usuario_id == usuario_id).first()
    if not cuenta:
        raise HTTPException(status_code=404, detail="Cuenta origen no encontrada")
    
    # 3. Validar Fondos
    if cuenta.saldo_actual < monto:
        raise HTTPException(status_code=400, detail="Saldo insuficiente en la cuenta seleccionada")
    
    if monto <= 0:
        raise HTTPException(status_code=400, detail="El monto debe ser mayor a 0")

    # 4. TRANSFERENCIA (ACID)
    cuenta.saldo_actual -= monto      # Restar de la billetera
    meta.monto_ahorrado += monto      # Sumar a la meta
    
    # --- 5. REGISTRAR EN BITÁCORA (NUEVO) ---
    historial = MetaHistorial(
        meta_id=meta.id,
        usuario_id=usuario_id,
        tipo="ABONO",
        monto=monto,
        nota=f"Abono desde cuenta: {cuenta.nombre}" # Guardamos de dónde vino
    )
    db.add(historial)

    db.commit()
    db.refresh(meta)
    return meta

# --- LÓGICA TRANSACCIONAL: RETIRAR (Actualizada) ---
def retirar_meta(db: Session, meta_id: int, cuenta_id: int, monto: float, usuario_id: int):
    # 1. Buscar Meta y Cuenta Destino
    meta = db.query(Meta).filter(Meta.id == meta_id, Meta.usuario_id == usuario_id).first()
    cuenta = db.query(Cuenta).filter(Cuenta.id == cuenta_id, Cuenta.usuario_id == usuario_id).first()
    
    if not meta or not cuenta:
        raise HTTPException(status_code=404, detail="Meta o Cuenta no encontrada")
        
    # 2. Validar que la meta tenga esa plata
    if meta.monto_ahorrado < monto:
        raise HTTPException(status_code=400, detail="No tienes tanto dinero ahorrado en esta meta")

    # 3. TRANSFERENCIA INVERSA
    meta.monto_ahorrado -= monto
    cuenta.saldo_actual += monto
    
    # --- 4. REGISTRAR EN BITÁCORA (NUEVO) ---
    historial = MetaHistorial(
        meta_id=meta.id,
        usuario_id=usuario_id,
        tipo="RETIRO",
        monto=monto,
        nota=f"Retiro hacia cuenta: {cuenta.nombre}" # Guardamos a dónde fue
    )
    db.add(historial)

    db.commit()
    db.refresh(meta)
    return meta

# --- NUEVA FUNCIÓN: OBTENER HISTORIAL ---
def get_historial(db: Session, meta_id: int, usuario_id: int):
    # Validar que la meta sea del usuario
    meta = db.query(Meta).filter(Meta.id == meta_id, Meta.usuario_id == usuario_id).first()
    if not meta:
        raise HTTPException(status_code=404, detail="Meta no encontrada")
        
    # Retornar historial ordenado por fecha (más reciente primero)
    return db.query(MetaHistorial).filter(MetaHistorial.meta_id == meta_id)\
             .order_by(MetaHistorial.fecha.desc()).all()

def update_meta(db: Session, meta_id: int, meta_in: MetaUpdate, usuario_id: int):
    db_meta = db.query(Meta).filter(Meta.id == meta_id, Meta.usuario_id == usuario_id).first()
    if not db_meta:
        raise HTTPException(status_code=404, detail="Meta no encontrada")
    
    # Actualizamos solo lo que venga
    if meta_in.nombre is not None:
        db_meta.nombre = meta_in.nombre
    if meta_in.monto_objetivo is not None:
        db_meta.monto_objetivo = meta_in.monto_objetivo
    if meta_in.fecha_limite is not None:
        db_meta.fecha_limite = meta_in.fecha_limite
    
    db.commit()
    db.refresh(db_meta)
    return db_meta

