from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from fastapi import HTTPException
from datetime import datetime
from decimal import Decimal

from app.models.categoria import Categoria
from app.models.movimiento import Movimiento
from app.schemas.categoria_schema import CategoriaCreate

def get_categorias_by_usuario(db: Session, usuario_id: int):
    # 1. Obtener todas las categorías ordenadas
    categorias = db.query(Categoria).filter(Categoria.usuario_id == usuario_id)\
                   .order_by(Categoria.estado.desc(), Categoria.nombre.asc()).all()

    # 2. Calcular el mes actual para filtrar los gastos
    hoy = datetime.now()
    mes_actual = hoy.month
    anio_actual = hoy.year

    resultado = []
    for cat in categorias:
        # 3. Sumar los movimientos de ESTE MES para esta categoría
        gasto_mes = db.query(func.sum(Movimiento.monto)).filter(
            Movimiento.categoria_id == cat.id,
            Movimiento.usuario_id == usuario_id,
            extract('month', Movimiento.fecha) == mes_actual,
            extract('year', Movimiento.fecha) == anio_actual
        ).scalar() or Decimal('0.00')

        # Convertimos el modelo a dict y le inyectamos el cálculo en vivo
        cat_dict = {
            "id": cat.id,
            "nombre": cat.nombre,
            "tipo": cat.tipo,
            "presupuesto_mensual": cat.presupuesto_mensual,
            "color_hex": cat.color_hex,
            "icono": cat.icono,
            "estado": cat.estado,
            "usuario_id": cat.usuario_id,
            "gasto_actual": gasto_mes # <--- ESTO ENVIARÁ EL CÁLCULO
        }
        resultado.append(cat_dict)

    return resultado

# Las demás funciones quedan exactamente igual
def create_categoria(db: Session, categoria: CategoriaCreate, usuario_id: int):
    existe = db.query(Categoria).filter(
        Categoria.usuario_id == usuario_id,
        Categoria.nombre == categoria.nombre,
        Categoria.tipo == categoria.tipo,
        Categoria.estado == True
    ).first()
    
    if existe:
        raise HTTPException(status_code=400, detail=f"Ya existe una categoría '{categoria.nombre}' en {categoria.tipo}")

    db_cat = Categoria(
        nombre=categoria.nombre,
        tipo=categoria.tipo,
        presupuesto_mensual=categoria.presupuesto_mensual,
        color_hex=categoria.color_hex,
        icono=categoria.icono,
        usuario_id=usuario_id,
        estado=True
    )
    db.add(db_cat)
    db.commit()
    db.refresh(db_cat)
    return db_cat

def update_categoria(db: Session, cat_id: int, cat_in: CategoriaCreate, usuario_id: int):
    db_cat = db.query(Categoria).filter(Categoria.id == cat_id, Categoria.usuario_id == usuario_id).first()
    if not db_cat:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    
    db_cat.nombre = cat_in.nombre
    db_cat.tipo = cat_in.tipo
    db_cat.presupuesto_mensual = cat_in.presupuesto_mensual
    db_cat.color_hex = cat_in.color_hex
    db_cat.icono = cat_in.icono
    
    db.commit()
    db.refresh(db_cat)
    return db_cat

def delete_categoria_inteligente(db: Session, cat_id: int, usuario_id: int):
    db_cat = db.query(Categoria).filter(Categoria.id == cat_id, Categoria.usuario_id == usuario_id).first()
    if not db_cat:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")

    tiene_movimientos = db.query(Movimiento).filter(Movimiento.categoria_id == cat_id).count() > 0

    if tiene_movimientos:
        db_cat.estado = False
        db.commit()
        return {"mensaje": "Categoría archivada porque tiene historial", "tipo": "SOFT"}
    else:
        db.delete(db_cat)
        db.commit()
        return {"mensaje": "Categoría eliminada permanentemente", "tipo": "HARD"}

def reactivar_categoria(db: Session, cat_id: int, usuario_id: int):
    db_cat = db.query(Categoria).filter(Categoria.id == cat_id, Categoria.usuario_id == usuario_id).first()
    if not db_cat:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    
    db_cat.estado = True
    db.commit()
    db.refresh(db_cat)
    return db_cat