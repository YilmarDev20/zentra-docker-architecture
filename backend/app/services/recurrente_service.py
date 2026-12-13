from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.recurrente import Recurrente
from app.models.categoria import Categoria
from app.models.cuenta import Cuenta
from app.schemas.recurrente_schema import RecurrenteCreate, RecurrenteUpdate
from datetime import datetime
from app.models.movimiento import Movimiento
from sqlalchemy import extract

def get_all(db: Session, usuario_id: int):
    return db.query(Recurrente).filter(Recurrente.usuario_id == usuario_id).all()

def create(db: Session, obj_in: RecurrenteCreate, usuario_id: int):
    cat = db.query(Categoria).filter(Categoria.id == obj_in.categoria_id, Categoria.usuario_id == usuario_id).first()
    if not cat:
        raise HTTPException(status_code=400, detail="Categoría no válida o no te pertenece")

    if obj_in.cuenta_origen_id:
        cue = db.query(Cuenta).filter(Cuenta.id == obj_in.cuenta_origen_id, Cuenta.usuario_id == usuario_id).first()
        if not cue:
            raise HTTPException(status_code=400, detail="Cuenta no válida o no te pertenece")

    db_obj = Recurrente(
        descripcion=obj_in.descripcion,
        monto_estimado=obj_in.monto_estimado,
        dia_generacion=obj_in.dia_generacion,
        categoria_id=obj_in.categoria_id,
        cuenta_origen_id=obj_in.cuenta_origen_id,
        comentario=obj_in.comentario, # <--- SE GUARDA EL NUEVO CAMPO
        activo=obj_in.activo,
        usuario_id=usuario_id
    )
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj

def update(db: Session, id: int, obj_in: RecurrenteUpdate, usuario_id: int):
    db_obj = db.query(Recurrente).filter(Recurrente.id == id, Recurrente.usuario_id == usuario_id).first()
    if not db_obj:
        raise HTTPException(status_code=404, detail="Pago recurrente no encontrado")

    if obj_in.descripcion is not None: db_obj.descripcion = obj_in.descripcion
    if obj_in.monto_estimado is not None: db_obj.monto_estimado = obj_in.monto_estimado
    if obj_in.dia_generacion is not None: db_obj.dia_generacion = obj_in.dia_generacion
    if obj_in.activo is not None: db_obj.activo = obj_in.activo
    if obj_in.categoria_id is not None: db_obj.categoria_id = obj_in.categoria_id
    if obj_in.cuenta_origen_id is not None: db_obj.cuenta_origen_id = obj_in.cuenta_origen_id
    if obj_in.comentario is not None: db_obj.comentario = obj_in.comentario # <--- SE ACTUALIZA

    db.commit()
    db.refresh(db_obj)
    return db_obj

def delete(db: Session, id: int, usuario_id: int):
    db_obj = db.query(Recurrente).filter(Recurrente.id == id, Recurrente.usuario_id == usuario_id).first()
    if not db_obj:
        raise HTTPException(status_code=404, detail="Pago recurrente no encontrado")
    
    db.delete(db_obj)
    db.commit()
    return {"mensaje": "Eliminado correctamente"}

def verificar_estado_pago(db: Session, recurrente_id: int, usuario_id: int):
    recurrente = db.query(Recurrente).filter(Recurrente.id == recurrente_id, Recurrente.usuario_id == usuario_id).first()
    if not recurrente:
        return {"pagado": False}

    hoy = datetime.now()
    mes_actual = hoy.month
    anio_actual = hoy.year

    movimiento = db.query(Movimiento).filter(
        Movimiento.usuario_id == usuario_id,
        Movimiento.descripcion == recurrente.descripcion,
        extract('month', Movimiento.fecha) == mes_actual,
        extract('year', Movimiento.fecha) == anio_actual
    ).first()

    if movimiento:
        return {"pagado": True, "fecha_pago": movimiento.fecha}
    
    return {"pagado": False}