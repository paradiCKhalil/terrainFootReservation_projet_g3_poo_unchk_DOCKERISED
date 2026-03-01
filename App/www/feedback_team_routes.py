"""
Routes Feedback et Équipes pour FastAPI
"""
from fastapi import APIRouter, Depends, HTTPException, Cookie
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from App.www.database import get_db
from App.services.auth import AuthService
from App.services.team import team_service, group_reservation_service
from App.services.feedback import feedback_service
from App.www.config import settings


# Pydantic Models
class FeedbackRequest(BaseModel):
    titre: str
    contenu: str
    note: int = 5
    categorie: str = "general"


# Routers
feedback_router = APIRouter(tags=["Feedback"])
team_router = APIRouter(tags=["Teams"])

# === ROUTES FEEDBACK ===

@feedback_router.post("")
async def create_feedback(
    feedback_data: FeedbackRequest,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Créer un nouveau feedback"""
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    success, message, feedback = feedback_service.create_feedback(
        db=db,
        user_id=user.id,
        titre=feedback_data.titre,
        contenu=feedback_data.contenu,
        note=feedback_data.note,
        categorie=feedback_data.categorie
    )
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {
        "success": True,
        "message": message,
        "data": {
            "id": feedback.id,
            "titre": feedback.titre,
            "note": feedback.note,
            "categorie": feedback.categorie,
            "statut": feedback.statut,
            "created_at": feedback.created_at.isoformat() if feedback.created_at else None
        }
    }


@feedback_router.get("/user/me")
async def get_my_feedbacks(
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Récupérer mes feedbacks"""
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    feedbacks = feedback_service.get_user_feedbacks(db, user.id)
    
    return {
        "success": True,
        "data": [
            {
                "id": f.id,
                "titre": f.titre,
                "contenu": f.contenu,
                "note": f.note,
                "categorie": f.categorie,
                "statut": f.statut,
                "reponse": f.reponse,
                "created_at": f.created_at.isoformat() if f.created_at else None
            }
            for f in feedbacks
        ]
    }


# === ROUTES ÉQUIPES ===

@team_router.post("")
async def create_team(
    nom: str,
    description: str = "",
    nombre_membres: int = 1,
    couleur_maillot: str = "",
    logo_url: str = "",
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Créer une équipe"""
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    success, message, team = team_service.create_team(
        db=db,
        user_id=user.id,
        nom=nom,
        description=description,
        nombre_membres=nombre_membres,
        couleur_maillot=couleur_maillot,
        logo_url=logo_url
    )
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {
        "success": True,
        "message": message,
        "data": {
            "id": team.id,
            "nom": team.nom,
            "nombre_membres": team.nombre_membres,
            "couleur_maillot": team.couleur_maillot,
            "created_at": team.created_at.isoformat() if team.created_at else None
        }
    }


@team_router.get("/user/me")
async def get_my_teams(
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Récupérer mes équipes"""
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    teams = team_service.get_user_teams(db, user.id)
    
    return {
        "success": True,
        "data": [
            {
                "id": t.id,
                "nom": t.nom,
                "description": t.description,
                "nombre_membres": t.nombre_membres,
                "couleur_maillot": t.couleur_maillot,
                "created_at": t.created_at.isoformat() if t.created_at else None
            }
            for t in teams
        ]
    }


@team_router.get("/{team_id}")
async def get_team_details(
    team_id: int,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Obtenir détails d'une équipe"""
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    team = team_service.get_team(db, team_id)
    
    if not team or team.createur_id != user.id:
        raise HTTPException(status_code=404, detail="Équipe non trouvée")
    
    return {
        "success": True,
        "data": {
            "id": team.id,
            "nom": team.nom,
            "description": team.description,
            "nombre_membres": team.nombre_membres,
            "couleur_maillot": team.couleur_maillot,
            "logo_url": team.logo_url,
            "created_at": team.created_at.isoformat() if team.created_at else None,
            "updated_at": team.updated_at.isoformat() if team.updated_at else None
        }
    }


@team_router.put("/{team_id}")
async def update_team(
    team_id: int,
    nom: str = None,
    description: str = None,
    nombre_membres: int = None,
    couleur_maillot: str = None,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Mettre à jour une équipe"""
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    # Préparer les données de mise à jour
    update_data = {}
    if nom is not None:
        update_data['nom'] = nom
    if description is not None:
        update_data['description'] = description
    if nombre_membres is not None:
        update_data['nombre_membres'] = nombre_membres
    if couleur_maillot is not None:
        update_data['couleur_maillot'] = couleur_maillot
    
    success, message = team_service.update_team(
        db=db,
        team_id=team_id,
        user_id=user.id,
        **update_data
    )
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {"success": True, "message": message}


@team_router.delete("/{team_id}")
async def delete_team(
    team_id: int,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Supprimer une équipe"""
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    success, message = team_service.delete_team(db, team_id, user.id)
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {"success": True, "message": message}


# === ROUTES RÉSERVATIONS GROUPÉES ===

@team_router.post("/{team_id}/reservations")
async def create_group_reservation(
    team_id: int,
    terrain_id: int,
    date_debut: str,
    date_fin: str,
    notes: str = "",
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Créer une réservation groupée pour une équipe"""
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    # Parser les dates
    try:
        date_debut_dt = datetime.fromisoformat(date_debut.replace('Z', '+00:00'))
        date_fin_dt = datetime.fromisoformat(date_fin.replace('Z', '+00:00'))
    except ValueError:
        raise HTTPException(status_code=400, detail="Format de date invalide")
    
    success, message, reservation = group_reservation_service.create_group_reservation(
        db=db,
        team_id=team_id,
        terrain_id=terrain_id,
        date_debut=date_debut_dt,
        date_fin=date_fin_dt,
        user_id=user.id,
        notes=notes
    )
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {
        "success": True,
        "message": message,
        "data": {
            "id": reservation.id,
            "terrain_id": reservation.terrain_id,
            "date_debut": reservation.date_debut.isoformat(),
            "date_fin": reservation.date_fin.isoformat(),
            "prix_total": float(reservation.prix_total),
            "statut": reservation.statut
        }
    }


@team_router.get("/{team_id}/reservations")
async def get_team_reservations(
    team_id: int,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Récupérer les réservations groupées d'une équipe"""
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    reservations = group_reservation_service.get_team_reservations(
        db=db,
        team_id=team_id,
        user_id=user.id
    )
    
    return {
        "success": True,
        "data": [
            {
                "id": r.id,
                "terrain_id": r.terrain_id,
                "date_debut": r.date_debut.isoformat(),
                "date_fin": r.date_fin.isoformat(),
                "prix_total": float(r.prix_total),
                "statut": r.statut,
                "created_at": r.created_at.isoformat() if r.created_at else None
            }
            for r in reservations
        ]
    }


# Exporters
__all__ = ["feedback_router", "team_router"]
