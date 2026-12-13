from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from fastapi import HTTPException
from datetime import datetime
from decimal import Decimal

from app.models.movimiento import Movimiento
from app.models.cuenta import Cuenta
from app.models.categoria import Categoria
from app.schemas.movimiento_schema import MovimientoCreate

def get_movimientos_by_usuario(db: Session, usuario_id: int, limit: int = 50):
    return db.query(Movimiento).filter(Movimiento.usuario_id == usuario_id)\
        .order_by(Movimiento.fecha.desc()).limit(limit).all()

def create_movimiento(db: Session, mov: MovimientoCreate, usuario_id: int):
    cuenta = db.query(Cuenta).filter(Cuenta.id == mov.cuenta_id, Cuenta.usuario_id == usuario_id).first()
    if not cuenta:
        raise HTTPException(status_code=404, detail="Cuenta no encontrada")
    
    categoria = db.query(Categoria).filter(Categoria.id == mov.categoria_id, Categoria.usuario_id == usuario_id).first()
    if not categoria:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")

    db_mov = Movimiento(
        tipo=mov.tipo,
        monto=mov.monto,
        descripcion=mov.descripcion,
        fecha=mov.fecha,
        cuenta_id=mov.cuenta_id,
        categoria_id=mov.categoria_id,
        usuario_id=usuario_id
    )
    db.add(db_mov)
    
    if mov.tipo == 'INGRESO':
        cuenta.saldo_actual += mov.monto
    elif mov.tipo == 'GASTO':
        cuenta.saldo_actual -= mov.monto
        
    db.commit()
    db.refresh(db_mov)

    # ==========================================
    # --- LÓGICA DE ALERTA DE PRESUPUESTO ---
    # ==========================================
    alerta = None
    if mov.tipo == 'GASTO' and categoria.presupuesto_mensual and categoria.presupuesto_mensual > 0:
        hoy = datetime.now()
        
        # Sumamos todos los gastos de este mes (incluyendo el que acabamos de guardar)
        gasto_total_mes = db.query(func.sum(Movimiento.monto)).filter(
            Movimiento.categoria_id == categoria.id,
            Movimiento.usuario_id == usuario_id,
            extract('month', Movimiento.fecha) == hoy.month,
            extract('year', Movimiento.fecha) == hoy.year
        ).scalar() or Decimal('0.00')

        # Si el gasto total supera el presupuesto, preparamos una alerta
        if gasto_total_mes > categoria.presupuesto_mensual:
            sobregiro = gasto_total_mes - categoria.presupuesto_mensual
            alerta = f"⚠️ Cuidado: Con este gasto has superado tu presupuesto de '{categoria.nombre}' por S/ {sobregiro:.2f}."

    # Convertimos a diccionario y añadimos la alerta
    response = {
        "id": db_mov.id,
        "tipo": db_mov.tipo,
        "monto": db_mov.monto,
        "descripcion": db_mov.descripcion,
        "fecha": db_mov.fecha,
        "cuenta_id": db_mov.cuenta_id,
        "categoria_id": db_mov.categoria_id,
        "usuario_id": db_mov.usuario_id
    }
    
    # Inyectamos el aviso mágico en la respuesta de la API
    return {"movimiento": response, "alerta_presupuesto": alerta}

def delete_movimiento(db: Session, mov_id: int, usuario_id: int):
    mov = db.query(Movimiento).filter(Movimiento.id == mov_id, Movimiento.usuario_id == usuario_id).first()
    if not mov:
        raise HTTPException(status_code=404, detail="Movimiento no encontrado")
    
    cuenta = db.query(Cuenta).filter(Cuenta.id == mov.cuenta_id).first()
    if cuenta:
        if mov.tipo == 'INGRESO':
            cuenta.saldo_actual -= mov.monto 
        elif mov.tipo == 'GASTO':
            cuenta.saldo_actual += mov.monto 
            
    db.delete(mov)
    db.commit()
    return {"mensaje": "Movimiento eliminado"}