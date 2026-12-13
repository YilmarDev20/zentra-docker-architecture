from sqlalchemy.orm import Session
from fastapi import HTTPException
from datetime import datetime

from app.models.prestamo import Persona, Prestamo
from app.schemas.prestamo_schema import (
    PersonaCreate, PersonaUpdate,
    PrestamoCreate, AmortizacionCreate, PrestamoEstadoUpdate
)
from app.schemas.movimiento_schema import MovimientoCreate 
from app.services import movimiento_service

# --- GESTIÓN DE PERSONAS ---
def get_personas(db: Session, usuario_id: int):
    return db.query(Persona).filter(Persona.usuario_id == usuario_id).all()

def create_persona(db: Session, obj_in: PersonaCreate, usuario_id: int):
    db_obj = Persona(**obj_in.dict(), usuario_id=usuario_id)
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj

# NUEVO: Editar Persona
def update_persona(db: Session, id: int, obj_in: PersonaUpdate, usuario_id: int):
    db_obj = db.query(Persona).filter(Persona.id == id, Persona.usuario_id == usuario_id).first()
    if not db_obj: raise HTTPException(status_code=404, detail="Persona no encontrada")

    if obj_in.nombre is not None: db_obj.nombre = obj_in.nombre
    if obj_in.telefono is not None: db_obj.telefono = obj_in.telefono
    if obj_in.tipo is not None: db_obj.tipo = obj_in.tipo

    db.commit()
    db.refresh(db_obj)
    return db_obj

def delete_persona(db: Session, id: int, usuario_id: int):
    db_obj = db.query(Persona).filter(Persona.id == id, Persona.usuario_id == usuario_id).first()
    if not db_obj: raise HTTPException(status_code=404, detail="Persona no encontrada")
    db.delete(db_obj)
    db.commit()
    return {"mensaje": "Contacto eliminado"}

# --- GESTIÓN DE PRÉSTAMOS ---
def get_prestamos(db: Session, usuario_id: int):
    return db.query(Prestamo).filter(Prestamo.usuario_id == usuario_id).order_by(Prestamo.estado.desc(), Prestamo.fecha_creacion.desc()).all()

def create_prestamo(db: Session, obj_in: PrestamoCreate, usuario_id: int):
    persona = db.query(Persona).filter(Persona.id == obj_in.persona_id, Persona.usuario_id == usuario_id).first()
    if not persona: raise HTTPException(status_code=404, detail="Persona no encontrada")

    db_prestamo = Prestamo(
        persona_id=obj_in.persona_id,
        usuario_id=usuario_id,
        tipo=obj_in.tipo,
        descripcion=obj_in.descripcion,
        monto_total=obj_in.monto_total,
        monto_pagado=0,
        estado="PENDIENTE",
        fecha_limite=obj_in.fecha_limite
    )
    db.add(db_prestamo)
    db.commit()
    db.refresh(db_prestamo)

    if obj_in.crear_movimiento and obj_in.cuenta_id and obj_in.categoria_id:
        tipo_mov = 'GASTO' if obj_in.tipo == 'POR_COBRAR' else 'INGRESO'
        desc_mov = f"Préstamo: {persona.nombre} - {obj_in.descripcion}"
        mov_data = MovimientoCreate(
            tipo=tipo_mov, monto=obj_in.monto_total, descripcion=desc_mov, fecha=datetime.now(),
            cuenta_id=obj_in.cuenta_id, categoria_id=obj_in.categoria_id
        )
        movimiento_service.create_movimiento(db=db, mov=mov_data, usuario_id=usuario_id)

    return db_prestamo

# NUEVO: Anular o Reactivar
def cambiar_estado_prestamo(db: Session, id: int, obj_in: PrestamoEstadoUpdate, usuario_id: int):
    db_obj = db.query(Prestamo).filter(Prestamo.id == id, Prestamo.usuario_id == usuario_id).first()
    if not db_obj: raise HTTPException(status_code=404, detail="Préstamo no encontrado")

    if obj_in.estado not in ['ANULADO', 'PENDIENTE']:
        raise HTTPException(status_code=400, detail="Estado inválido")
    
    # Si estaba pagado no se debería anular tan fácil, pero lo permitimos como "corrección manual"
    db_obj.estado = obj_in.estado
    db.commit()
    db.refresh(db_obj)
    return db_obj

def amortizar_prestamo(db: Session, prestamo_id: int, obj_in: AmortizacionCreate, usuario_id: int):
    prestamo = db.query(Prestamo).filter(Prestamo.id == prestamo_id, Prestamo.usuario_id == usuario_id).first()
    if not prestamo: raise HTTPException(status_code=404, detail="Préstamo no encontrado")

    nuevo_pagado = prestamo.monto_pagado + obj_in.monto
    if nuevo_pagado > prestamo.monto_total:
        raise HTTPException(status_code=400, detail="El monto excede la deuda total")

    prestamo.monto_pagado = nuevo_pagado
    if prestamo.monto_pagado >= prestamo.monto_total:
        prestamo.estado = "PAGADO"
    
    db.commit()
    db.refresh(prestamo)

    if obj_in.crear_movimiento and obj_in.cuenta_id and obj_in.categoria_id:
        tipo_mov = 'INGRESO' if prestamo.tipo == 'POR_COBRAR' else 'GASTO'
        desc_mov = f"Amortización: {prestamo.persona.nombre} - {prestamo.descripcion}"
        mov_data = MovimientoCreate(
            tipo=tipo_mov, monto=obj_in.monto, descripcion=desc_mov, fecha=datetime.now(),
            cuenta_id=obj_in.cuenta_id, categoria_id=obj_in.categoria_id
        )
        movimiento_service.create_movimiento(db=db, mov=mov_data, usuario_id=usuario_id)

    return prestamo

def delete_prestamo(db: Session, id: int, usuario_id: int):
    db_obj = db.query(Prestamo).filter(Prestamo.id == id, Prestamo.usuario_id == usuario_id).first()
    if not db_obj: raise HTTPException(status_code=404, detail="Préstamo no encontrado")
    
    db.delete(db_obj)
    db.commit()
    return {"mensaje": "Préstamo eliminado"}