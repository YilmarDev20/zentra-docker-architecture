from pydantic import BaseModel
from typing import List, Optional
from decimal import Decimal
from app.schemas.movimiento_schema import MovimientoResponse

class DashboardKpis(BaseModel):
    saldo_total: Decimal
    ingresos_mes: Decimal
    gastos_mes: Decimal
    ahorro_neto: Decimal
    # --- NUEVOS KPIs DE PRÉSTAMOS ---
    total_por_cobrar: Decimal
    total_por_pagar: Decimal

class MetaDashboard(BaseModel):
    id: int
    nombre: str
    monto_objetivo: Decimal
    monto_ahorrado: Decimal
    porcentaje: Decimal

# --- NUEVO: Esquema Unificado de Alertas ---
class AlertaDashboard(BaseModel):
    origen_id: int         # ID original (del recurrente o del préstamo)
    tipo_alerta: str       # 'RECURRENTE', 'POR_PAGAR', 'POR_COBRAR'
    descripcion: str       # Ej: "Netflix" o "Teodora - Fiado"
    monto_estimado: Decimal
    dias_restantes: int
    estado_pago: str       # 'PAGADO', 'VENCIDO', 'HOY', 'PENDIENTE'

class DashboardResponse(BaseModel):
    kpis: DashboardKpis
    movimientos_recientes: List[MovimientoResponse]
    metas_activas: List[MetaDashboard]
    alertas: List[AlertaDashboard] # <--- Reemplaza a "proximos_pagos"