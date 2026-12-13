from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api import deps
from app.models.usuarios import Usuario
from app.schemas.reporte_schema import DashboardResponse

# --- 1. AQUÍ ESTÁ EL CAMBIO: Importamos sin "s" ---
from app.services import reporte_service 

router = APIRouter()

@router.get("/dashboard", response_model=DashboardResponse)
def get_dashboard_data(
    db: Session = Depends(deps.get_db),
    current_user: Usuario = Depends(deps.get_current_user)
):
    """
    Obtiene los KPIs principales y los últimos movimientos para la pantalla principal.
    """
    # --- 2. AQUÍ TAMBIÉN USAMOS SIN "s" ---
    return reporte_service.obtener_datos_dashboard(db=db, usuario_id=current_user.id)