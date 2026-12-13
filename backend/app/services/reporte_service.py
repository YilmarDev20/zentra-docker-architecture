from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from datetime import datetime
from decimal import Decimal
from app.models.cuenta import Cuenta
from app.models.movimiento import Movimiento
from app.models.meta import Meta
from app.models.recurrente import Recurrente
from app.models.prestamo import Prestamo # <--- IMPORTANTE AGREGAR ESTO

def obtener_datos_dashboard(db: Session, usuario_id: int):
    hoy = datetime.now()
    inicio_mes = hoy.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    mes_actual = hoy.month
    anio_actual = hoy.year
    dia_actual = hoy.day

    # ==========================================
    # 1. KPIs BÁSICOS
    # ==========================================
    saldo_total = db.query(func.sum(Cuenta.saldo_actual)).filter(Cuenta.usuario_id == usuario_id, Cuenta.estado == True).scalar() or Decimal('0.00')
    ingresos_mes = db.query(func.sum(Movimiento.monto)).filter(Movimiento.usuario_id == usuario_id, Movimiento.tipo == 'INGRESO', Movimiento.fecha >= inicio_mes).scalar() or Decimal('0.00')
    gastos_mes = db.query(func.sum(Movimiento.monto)).filter(Movimiento.usuario_id == usuario_id, Movimiento.tipo == 'GASTO', Movimiento.fecha >= inicio_mes).scalar() or Decimal('0.00')
    ahorro_neto = ingresos_mes - gastos_mes

    # ==========================================
    # 2. KPIs DE PRÉSTAMOS Y DEUDAS
    # ==========================================
    prestamos_db = db.query(Prestamo).filter(Prestamo.usuario_id == usuario_id, Prestamo.estado == 'PENDIENTE').all()
    
    total_por_cobrar = Decimal('0.00')
    total_por_pagar = Decimal('0.00')
    
    for p in prestamos_db:
        deuda_restante = p.monto_total - p.monto_pagado
        if p.tipo == 'POR_COBRAR':
            total_por_cobrar += deuda_restante
        elif p.tipo == 'POR_PAGAR':
            total_por_pagar += deuda_restante

    # ==========================================
    # 3. ÚLTIMOS MOVIMIENTOS Y METAS (Sin cambios)
    # ==========================================
    movimientos_recientes = db.query(Movimiento).filter(Movimiento.usuario_id == usuario_id).order_by(Movimiento.fecha.desc()).limit(5).all()
    for mov in movimientos_recientes:
        mov.nombre_cuenta = mov.cuenta.nombre if mov.cuenta else "Desconocida"
        mov.nombre_categoria = mov.categoria.nombre if mov.categoria else "General"

    metas_db = db.query(Meta).filter(Meta.usuario_id == usuario_id).all()
    metas_activas = []
    for meta in metas_db:
        if meta.monto_ahorrado < meta.monto_objetivo:
            porcentaje = (meta.monto_ahorrado / meta.monto_objetivo) * 100 if meta.monto_objetivo > 0 else 0
            metas_activas.append({
                "id": meta.id,
                "nombre": meta.nombre,
                "monto_objetivo": meta.monto_objetivo,
                "monto_ahorrado": meta.monto_ahorrado,
                "porcentaje": Decimal(porcentaje).quantize(Decimal('0.00'))
            })
    metas_activas = sorted(metas_activas, key=lambda x: x['porcentaje'], reverse=True)[:3]

    # ==========================================
    # 4. ALERTAS UNIFICADAS (Recurrentes + Préstamos)
    # ==========================================
    alertas_lista = []

    # A. Inyectar Recurrentes
    recurrentes_db = db.query(Recurrente).filter(Recurrente.usuario_id == usuario_id, Recurrente.activo == True).all()
    for req in recurrentes_db:
        mov_pago = db.query(Movimiento).filter(
            Movimiento.usuario_id == usuario_id, Movimiento.descripcion == req.descripcion,
            extract('month', Movimiento.fecha) == mes_actual, extract('year', Movimiento.fecha) == anio_actual
        ).first()

        dias_restantes = req.dia_generacion - dia_actual
        if mov_pago: estado_pago = "PAGADO"
        elif dias_restantes < 0: estado_pago = "VENCIDO"
        elif dias_restantes == 0: estado_pago = "HOY"
        else: estado_pago = "PENDIENTE"

        if estado_pago != "PAGADO":
            alertas_lista.append({
                "origen_id": req.id,
                "tipo_alerta": "RECURRENTE",
                "descripcion": req.descripcion,
                "monto_estimado": req.monto_estimado,
                "dias_restantes": dias_restantes,
                "estado_pago": estado_pago
            })

    # B. Inyectar Préstamos con fecha límite
    for p in prestamos_db:
        if p.fecha_limite: # Solo si le pusimos fecha límite
            dias_restantes = (p.fecha_limite - hoy.date()).days
            if dias_restantes < 0: estado_pago = "VENCIDO"
            elif dias_restantes == 0: estado_pago = "HOY"
            else: estado_pago = "PENDIENTE"

            nombre_contacto = p.persona.nombre if p.persona else "Desconocido"
            
            alertas_lista.append({
                "origen_id": p.id,
                "tipo_alerta": p.tipo, # 'POR_COBRAR' o 'POR_PAGAR'
                "descripcion": f"{nombre_contacto} ({p.descripcion})",
                "monto_estimado": p.monto_total - p.monto_pagado, # Solo lo que falta pagar
                "dias_restantes": dias_restantes,
                "estado_pago": estado_pago
            })

    # Ordenar unificado: Los más urgentes primero (menor cantidad de días restantes)
    alertas_lista = sorted(alertas_lista, key=lambda x: x['dias_restantes'])[:5]

    # ==========================================
    # RETORNO
    # ==========================================
    return {
        "kpis": {
            "saldo_total": saldo_total,
            "ingresos_mes": ingresos_mes,
            "gastos_mes": gastos_mes,
            "ahorro_neto": ahorro_neto,
            "total_por_cobrar": total_por_cobrar,
            "total_por_pagar": total_por_pagar
        },
        "movimientos_recientes": movimientos_recientes,
        "metas_activas": metas_activas,
        "alertas": alertas_lista # <--- Lista unificada
    }