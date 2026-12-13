from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.api import deps
from app.models.usuarios import Usuario
from app.schemas.prestamo_schema import (
    PersonaCreate, PersonaUpdate, PersonaResponse, 
    PrestamoCreate, PrestamoResponse, 
    AmortizacionCreate, PrestamoEstadoUpdate
)
from app.services import prestamo_service

router = APIRouter()

# --- RUTAS DE PERSONAS (Contactos) ---
@router.get("/personas", response_model=List[PersonaResponse])
def listar_personas(db: Session = Depends(deps.get_db), current_user: Usuario = Depends(deps.get_current_user)):
    return prestamo_service.get_personas(db=db, usuario_id=current_user.id)

@router.post("/personas", response_model=PersonaResponse)
def crear_persona(persona: PersonaCreate, db: Session = Depends(deps.get_db), current_user: Usuario = Depends(deps.get_current_user)):
    return prestamo_service.create_persona(db=db, obj_in=persona, usuario_id=current_user.id)

# NUEVO: Editar Persona
@router.put("/personas/{id}", response_model=PersonaResponse)
def actualizar_persona(id: int, persona: PersonaUpdate, db: Session = Depends(deps.get_db), current_user: Usuario = Depends(deps.get_current_user)):
    return prestamo_service.update_persona(db=db, id=id, obj_in=persona, usuario_id=current_user.id)

@router.delete("/personas/{id}")
def eliminar_persona(id: int, db: Session = Depends(deps.get_db), current_user: Usuario = Depends(deps.get_current_user)):
    return prestamo_service.delete_persona(db=db, id=id, usuario_id=current_user.id)

# --- RUTAS DE PRÉSTAMOS ---
@router.get("/", response_model=List[PrestamoResponse])
def listar_prestamos(db: Session = Depends(deps.get_db), current_user: Usuario = Depends(deps.get_current_user)):
    return prestamo_service.get_prestamos(db=db, usuario_id=current_user.id)

@router.post("/", response_model=PrestamoResponse)
def crear_prestamo(prestamo: PrestamoCreate, db: Session = Depends(deps.get_db), current_user: Usuario = Depends(deps.get_current_user)):
    return prestamo_service.create_prestamo(db=db, obj_in=prestamo, usuario_id=current_user.id)

@router.post("/{id}/amortizar", response_model=PrestamoResponse)
def amortizar_prestamo(id: int, amortizacion: AmortizacionCreate, db: Session = Depends(deps.get_db), current_user: Usuario = Depends(deps.get_current_user)):
    return prestamo_service.amortizar_prestamo(db=db, prestamo_id=id, obj_in=amortizacion, usuario_id=current_user.id)

# NUEVO: Cambiar Estado (Anular / Reactivar)
@router.patch("/{id}/estado", response_model=PrestamoResponse)
def cambiar_estado(id: int, estado: PrestamoEstadoUpdate, db: Session = Depends(deps.get_db), current_user: Usuario = Depends(deps.get_current_user)):
    return prestamo_service.cambiar_estado_prestamo(db=db, id=id, obj_in=estado, usuario_id=current_user.id)

@router.delete("/{id}")
def eliminar_prestamo(id: int, db: Session = Depends(deps.get_db), current_user: Usuario = Depends(deps.get_current_user)):
    return prestamo_service.delete_prestamo(db=db, id=id, usuario_id=current_user.id)