"""
Routes Administrateur pour FastAPI
Gestion des administrateurs, feedback, réservations et statistiques
"""
from fastapi import APIRouter, Depends, HTTPException, Cookie, Body, UploadFile, File, Form
from pydantic import BaseModel
from sqlalchemy.orm import Session, joinedload
from datetime import datetime, timedelta
from App.www.database import get_db
from App.services.auth import AuthService
from App.services.reservation import terrain_service, reservation_service
from App.services.feedback import feedback_service
from App.www.config import settings
from App.includes.models import UserRole, User, TerrainReservation, Terrain
import os
import uuid
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

# === PYDANTIC MODELS ===

class TerrainCreate(BaseModel):
    """Modèle pour créer un terrain"""
    nom: str
    capacite: int
    prix_par_heure: float
    description: str = ""
    localisation: str = ""
    type_surface: str = "synthetique"
    image_url: str = ""

class MatchCreate(BaseModel):
    """Modèle pour créer un match"""
    nom: str
    equipe_1: str
    equipe_2: str
    date_match: str  # Format: "2026-03-15T18:00:00"
    description: str = ""
    localisation: str = ""
    image_url: str = ""

# Créer le router admin
admin_router = APIRouter(tags=["Admin"])


def require_admin(db: Session, session_token: str, required_roles: list = None):
    """
    Middleware pour vérifier les permissions admin
    """
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    # Vérifier les permissions
    is_admin = user.role in [
        UserRole.ADMIN_FULL,
        UserRole.ADMIN_BILLETS,
        UserRole.ADMIN_TERRAINS,
        UserRole.ADMIN_RESERVATIONS
    ]
    
    if not is_admin:
        raise HTTPException(status_code=403, detail="Permissions insuffisantes")
    
    if required_roles and user.role not in required_roles and user.role != UserRole.ADMIN_FULL:
        raise HTTPException(status_code=403, detail="Rôle insuffisant pour cette action")
    
    return user


# === ROUTES FEEDBACK ADMIN ===

@admin_router.get("/feedbacks")
async def get_all_feedbacks(
    statut: str = None,
    categorie: str = None,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Récupérer tous les feedbacks"""
    
    user = require_admin(db, session_token)
    
    feedbacks = feedback_service.get_all_feedbacks(
        db=db,
        statut=statut,
        categorie=categorie
    )
    
    return {
        "success": True,
        "total": len(feedbacks),
        "data": [
            {
                "id": f.id,
                "user": {
                    "id": f.user.id if f.user else None,
                    "first_name": f.user.first_name if f.user else "N/A",
                    "last_name": f.user.last_name if f.user else "N/A",
                    "email": f.user.email if f.user else "N/A",
                    "phone": f.user.phone if f.user else "N/A"
                } if f.user else None,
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


@admin_router.post("/feedbacks/{feedback_id}/mark-read")
async def mark_feedback_read(
    feedback_id: int,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Marquer un feedback comme lu"""
    
    user = require_admin(db, session_token)
    
    success, message = feedback_service.mark_feedback_as_read(db, feedback_id)
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {"success": True, "message": message}


@admin_router.post("/feedbacks/{feedback_id}/reply")
async def reply_feedback(
    feedback_id: int,
    reponse: str = Body(..., embed=True),
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Répondre à un feedback"""
    
    user = require_admin(db, session_token)
    
    success, message = feedback_service.reply_feedback(db, feedback_id, reponse)
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {"success": True, "message": message}


# === ROUTES GESTION UTILISATEURS ===

@admin_router.get("/users")
async def get_all_users(
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Récupérer tous les utilisateurs"""
    
    user = require_admin(db, session_token)
    
    users = db.query(User).order_by(User.created_at.desc()).all()
    
    return {
        "success": True,
        "total": len(users),
        "data": [
            {
                "id": u.id,
                "username": u.username,
                "email": u.email,
                "phone": u.phone,
                "role": u.role.value if hasattr(u.role, 'value') else str(u.role),
                "is_active": u.is_active,
                "created_at": u.created_at.isoformat() if u.created_at else None
            }
            for u in users
        ]
    }


# === ROUTES RÉSERVATIONS ADMIN ===

@admin_router.get("/reservations")
async def get_all_reservations(
    statut: str = None,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Récupérer toutes les réservations avec relations imbriquées"""
    
    user = require_admin(db, session_token, [
        UserRole.ADMIN_FULL,
        UserRole.ADMIN_RESERVATIONS
    ])
    
    query = db.query(TerrainReservation).options(
        joinedload(TerrainReservation.user),
        joinedload(TerrainReservation.terrain)
    )
    
    if statut:
        query = query.filter(TerrainReservation.statut == statut)
    
    reservations = query.order_by(TerrainReservation.date_debut.desc()).all()
    
    return {
        "success": True,
        "total": len(reservations),
        "data": [
            {
                "id": r.id,
                "user_id": r.user_id,
                "user": {
                    "id": r.user.id if r.user else None,
                    "first_name": r.user.first_name if r.user else "N/A",
                    "last_name": r.user.last_name if r.user else "N/A",
                    "username": r.user.username if r.user else "N/A",
                    "email": r.user.email if r.user else "N/A"
                } if r.user else None,
                "terrain_id": r.terrain_id,
                "terrain": {
                    "id": r.terrain.id if r.terrain else None,
                    "nom": r.terrain.nom if r.terrain else "N/A",
                    "description": r.terrain.description if r.terrain else None,
                    "prix_par_heure": float(r.terrain.prix_par_heure) if r.terrain else 0,
                    "localisation": r.terrain.localisation if r.terrain else None
                } if r.terrain else None,
                "date_debut": r.date_debut.isoformat(),
                "date_fin": r.date_fin.isoformat(),
                "nombre_personnes": r.nombre_personnes,
                "prix_total": float(r.prix_total),
                "statut": r.statut,
                "notes": r.notes,
                "created_at": r.created_at.isoformat() if r.created_at else None
            }
            for r in reservations
        ]
    }


@admin_router.post("/reservations/{reservation_id}/confirm")
async def admin_confirm_reservation(
    reservation_id: int,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Admin confirme une réservation"""
    
    user = require_admin(db, session_token, [
        UserRole.ADMIN_FULL,
        UserRole.ADMIN_RESERVATIONS
    ])
    
    success, message = reservation_service.confirm_reservation(db, reservation_id)
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {"success": True, "message": message}


@admin_router.post("/reservations/{reservation_id}/cancel")
async def admin_cancel_reservation(
    reservation_id: int,
    reason: str = "",
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Admin annule une réservation"""
    
    user = require_admin(db, session_token, [
        UserRole.ADMIN_FULL,
        UserRole.ADMIN_RESERVATIONS
    ])
    
    success, message = reservation_service.cancel_reservation(db, reservation_id, reason)
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {"success": True, "message": message}


# === ROUTES BILLETS ADMIN ===

@admin_router.get("/billets")
async def get_all_billets(
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Récupérer tous les billets"""
    
    user = require_admin(db, session_token)
    
    from App.includes.models import Billet, User
    
    billets = db.query(Billet).options(
        joinedload(Billet.user)
    ).order_by(Billet.date_achat.desc()).all()
    
    return {
        "success": True,
        "total": len(billets),
        "data": [
            {
                "id": b.id,
                "numero_billet": b.numero_billet,
                "user": {
                    "id": b.user.id,
                    "username": b.user.username
                } if b.user else None,
                "prix": float(b.prix),
                "statut": b.statut,
                "date_achat": b.date_achat.isoformat() if b.date_achat else None,
                "date_utilisation": b.date_utilisation.isoformat() if b.date_utilisation else None
            }
            for b in billets
        ]
    }


# === ROUTES TERRAINS ADMIN ===

@admin_router.post("/terrains")
async def admin_create_terrain(
    nom: str = Form(...),
    capacite: int = Form(...),
    prix_par_heure: float = Form(...),
    description: str = Form(""),
    localisation: str = Form(""),
    type_surface: str = Form("synthetique"),
    image: UploadFile = File(None),
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Admin crée un nouveau terrain avec image optionnelle"""
    
    user = require_admin(db, session_token, [
        UserRole.ADMIN_FULL,
        UserRole.ADMIN_TERRAINS
    ])
    
    image_url = ""
    
    # Gérer l'upload d'image si présente
    if image and image.filename:
        try:
            # Valider le type de fichier
            allowed_extensions = {'jpg', 'jpeg', 'png', 'gif', 'webp'}
            file_ext = image.filename.rsplit('.', 1)[-1].lower()
            
            if file_ext not in allowed_extensions:
                raise HTTPException(status_code=400, detail=f"Format d'image non accepté. Acceptés: {', '.join(allowed_extensions)}")
            
            # Valider la taille (max 5MB)
            file_size = 0
            file_content = await image.read()
            file_size = len(file_content)
            
            if file_size > 5 * 1024 * 1024:  # 5MB
                raise HTTPException(status_code=400, detail="La taille de l'image dépasse 5MB")
            
            # Générer un nom unique pour le fichier
            unique_filename = f"{uuid.uuid4()}.{file_ext}"
            
            # Créer le répertoire s'il n'existe pas
            upload_dir = Path("/app/App/front/assets/contents/uploads/images")
            upload_dir.mkdir(parents=True, exist_ok=True)
            
            # Sauvegarder le fichier
            file_path = upload_dir / unique_filename
            with open(file_path, "wb") as f:
                f.write(file_content)
            
            # Générer l'URL relative
            image_url = f"/assets/contents/uploads/images/{unique_filename}"
            
            logger.info(f"[OK] Image terrain sauvegardée: {unique_filename}")
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Erreur lors de l'upload d'image: {e}")
            raise HTTPException(status_code=500, detail=f"Erreur lors de l'upload de l'image: {str(e)}")
    
    success, message, terrain = terrain_service.create_terrain(
        db=db,
        nom=nom,
        capacite=int(capacite),
        prix_par_heure=float(prix_par_heure),
        description=description,
        localisation=localisation,
        type_surface=type_surface,
        image_url=image_url
    )
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {
        "success": True,
        "message": message,
        "data": {
            "id": terrain.id,
            "nom": terrain.nom,
            "capacite": terrain.capacite,
            "prix_par_heure": float(terrain.prix_par_heure),
            "image_url": terrain.image_url
        }
    }


@admin_router.put("/terrains/{terrain_id}")
async def admin_update_terrain(
    terrain_id: int,
    nom: str = Form(...),
    capacite: int = Form(...),
    prix_par_heure: float = Form(...),
    description: str = Form(""),
    localisation: str = Form(""),
    type_surface: str = Form("synthetique"),
    image: UploadFile = File(None),
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Admin modifie un terrain existant"""
    
    user = require_admin(db, session_token, [
        UserRole.ADMIN_FULL,
        UserRole.ADMIN_TERRAINS
    ])
    
    # Récupérer le terrain existant
    terrain = db.query(Terrain).filter(Terrain.id == terrain_id).first()
    if not terrain:
        raise HTTPException(status_code=404, detail="Terrain non trouvé")
    
    image_url = terrain.image_url  # Garder l'URL existante par défaut
    
    # Gérer l'upload d'image si une nouvelle image est fournie
    if image and image.filename:
        try:
            # Valider le type de fichier
            allowed_extensions = {'jpg', 'jpeg', 'png', 'gif', 'webp'}
            file_ext = image.filename.rsplit('.', 1)[-1].lower()
            
            if file_ext not in allowed_extensions:
                raise HTTPException(status_code=400, detail=f"Format d'image non accepté. Acceptés: {', '.join(allowed_extensions)}")
            
            # Valider la taille (max 5MB)
            file_content = await image.read()
            file_size = len(file_content)
            
            if file_size > 5 * 1024 * 1024:  # 5MB
                raise HTTPException(status_code=400, detail="La taille de l'image dépasse 5MB")
            
            # Générer un nom unique pour le fichier
            unique_filename = f"{uuid.uuid4()}.{file_ext}"
            
            # Créer le répertoire s'il n'existe pas
            upload_dir = Path("/app/App/front/assets/contents/uploads/images")
            upload_dir.mkdir(parents=True, exist_ok=True)
            
            # Sauvegarder le fichier
            file_path = upload_dir / unique_filename
            with open(file_path, "wb") as f:
                f.write(file_content)
            
            # Générer l'URL relative
            image_url = f"/assets/contents/uploads/images/{unique_filename}"
            
            logger.info(f"[OK] Image terrain mise à jour: {unique_filename}")
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Erreur lors de l'upload d'image: {e}")
            raise HTTPException(status_code=500, detail=f"Erreur lors de l'upload de l'image: {str(e)}")
    
    # Mettre à jour le terrain
    terrain.nom = nom
    terrain.capacite = int(capacite)
    terrain.prix_par_heure = float(prix_par_heure)
    terrain.description = description
    terrain.localisation = localisation
    terrain.type_surface = type_surface
    if image and image.filename:  # Seulement mettre à jour l'image si nouvelle fournie
        terrain.image_url = image_url
    
    try:
        db.commit()
        db.refresh(terrain)
        logger.info(f"[OK] Terrain {terrain_id} mis à jour")
        
        return {
            "success": True,
            "message": "Terrain modifié avec succès",
            "data": {
                "id": terrain.id,
                "nom": terrain.nom,
                "description": terrain.description,
                "capacite": terrain.capacite,
                "prix_par_heure": float(terrain.prix_par_heure),
                "localisation": terrain.localisation,
                "type_surface": terrain.type_surface,
                "image_url": terrain.image_url
            }
        }
    except Exception as e:
        db.rollback()
        logger.error(f"[ERROR] Erreur lors de la mise à jour du terrain: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors de la mise à jour: {str(e)}")


@admin_router.delete("/terrains/{terrain_id}")
async def delete_terrain(
    terrain_id: int,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Admin supprime un terrain"""
    
    user = require_admin(db, session_token, [
        UserRole.ADMIN_FULL,
        UserRole.ADMIN_TERRAINS
    ])
    
    # Récupérer le terrain
    terrain = db.query(Terrain).filter(Terrain.id == terrain_id).first()
    if not terrain:
        raise HTTPException(status_code=404, detail="Terrain non trouvé")
    
    terrain_nom = terrain.nom
    
    try:
        # Supprimer d'abord toutes les réservations associées
        db.query(TerrainReservation).filter(
            TerrainReservation.terrain_id == terrain_id
        ).delete()
        
        # Puis supprimer le terrain
        db.delete(terrain)
        db.commit()
        
        logger.info(f"[OK] Terrain {terrain_id} ({terrain_nom}) supprimé avec ses réservations")
        
        return {
            "success": True,
            "message": f"Terrain '{terrain_nom}' et toutes ses réservations ont été supprimés"
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"[ERROR] Erreur lors de la suppression du terrain: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors de la suppression: {str(e)}")


# === ROUTES ANALYTIQUES ===

@admin_router.get("/analytics/dashboard")
async def get_dashboard_analytics(
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Obtenir les statistiques du dashboard"""
    
    user = require_admin(db, session_token)
    
    from App.includes.models import TerrainReservation, User, Paiement
    
    # Statistiques
    total_users = db.query(User).count()
    total_reservations = db.query(TerrainReservation).count()
    reservations_confirmees = db.query(TerrainReservation).filter(
        TerrainReservation.statut == "confirmee"
    ).count()
    total_paiements = db.query(Paiement).count()
    paiements_complets = db.query(Paiement).filter(
        Paiement.statut == "complete"
    ).count()
    
    # Revenus totaux
    from sqlalchemy import func
    revenus = db.query(func.sum(Paiement.montant)).filter(
        Paiement.statut == "complete"
    ).scalar() or 0
    
    return {
        "success": True,
        "data": {
            "total_users": total_users,
            "total_reservations": total_reservations,
            "reservations_confirmees": reservations_confirmees,
            "total_paiements": total_paiements,
            "paiements_complets": paiements_complets,
            "revenus_totaux": float(revenus),
            "devise": "XOF"
        }
    }


# === ROUTES GESTION DE PAIEMENTS ===

@admin_router.get("/payments")
async def get_all_payments(
    statut: str = None,
    methode: str = None,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Récupérer tous les paiements"""
    
    user = require_admin(db, session_token)
    
    from App.includes.models import Paiement
    
    query = db.query(Paiement)
    
    if statut:
        query = query.filter(Paiement.statut == statut)
    
    if methode:
        query = query.filter(Paiement.methode == methode)
    
    paiements = query.order_by(Paiement.date_transaction.desc()).all()
    
    return {
        "success": True,
        "total": len(paiements),
        "data": [
            {
                "id": p.id,
                "reference": p.reference_transaction,
                "reference_transaction": p.reference_transaction,
                "user": {
                    "username": p.user.username if p.user else "N/A",
                    "email": p.user.email if p.user else "N/A"
                },
                "montant": float(p.montant),
                "devise": p.devise,
                "methode": p.methode,
                "statut": p.statut,
                "date_transaction": p.date_transaction.isoformat() if p.date_transaction else None,
                "created_at": p.created_at.isoformat() if p.created_at else None
            }
            for p in paiements
        ]
    }


# === ROUTES DÉTAILS UTILISATEUR ===

@admin_router.get("/users/{user_id}")
async def get_user_details(
    user_id: int,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Récupérer les détails d'un utilisateur avec historique"""
    
    user = require_admin(db, session_token)
    
    target_user = db.query(User).filter(User.id == user_id).first()
    if not target_user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    
    from App.includes.models import TerrainReservation, Billet
    
    # Historique des réservations
    reservations = db.query(TerrainReservation).filter(
        TerrainReservation.user_id == user_id
    ).order_by(TerrainReservation.date_debut.desc()).all()
    
    # Historique des billets
    billets = db.query(Billet).filter(
        Billet.user_id == user_id
    ).order_by(Billet.date_achat.desc()).all() if hasattr(Billet, 'user_id') else []
    
    return {
        "success": True,
        "data": {
            "id": target_user.id,
            "username": target_user.username,
            "email": target_user.email,
            "phone": target_user.phone,
            "role": target_user.role.value if hasattr(target_user.role, 'value') else str(target_user.role),
            "is_active": target_user.is_active,
            "created_at": target_user.created_at.isoformat() if target_user.created_at else None,
            "updated_at": target_user.updated_at.isoformat() if hasattr(target_user, 'updated_at') and target_user.updated_at else None,
            "reservations": [
                {
                    "id": r.id,
                    "terrain_id": r.terrain_id,
                    "date_debut": r.date_debut.isoformat() if r.date_debut else None,
                    "date_fin": r.date_fin.isoformat() if r.date_fin else None,
                    "prix": float(r.prix) if r.prix else 0,
                    "statut": r.statut,
                    "created_at": r.created_at.isoformat() if r.created_at else None
                }
                for r in reservations
            ],
            "billets": [
                {
                    "id": b.id,
                    "billeterie_id": b.billeterie_id if hasattr(b, 'billeterie_id') else None,
                    "quantite": b.quantite if hasattr(b, 'quantite') else 1,
                    "prix": float(b.prix) if hasattr(b, 'prix') else 0,
                    "date_achat": b.date_achat.isoformat() if hasattr(b, 'date_achat') and b.date_achat else None
                }
                for b in billets
            ]
        }
    }


@admin_router.put("/users/{user_id}/role")
async def update_user_role(
    user_id: int,
    nouvelle_role: str = Body(..., embed=True),
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Modifier le rôle d'un utilisateur"""
    
    user = require_admin(db, session_token)
    
    target_user = db.query(User).filter(User.id == user_id).first()
    if not target_user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    
    # Valider le rôle
    roles_valides = [role.value for role in UserRole]
    if nouvelle_role not in roles_valides:
        raise HTTPException(status_code=400, detail=f"Rôle invalide. Rôles valides: {', '.join(roles_valides)}")
    
    target_user.role = UserRole(nouvelle_role)
    db.commit()
    
    return {
        "success": True,
        "message": f"Rôle de {target_user.username} mis à jour en {nouvelle_role}",
        "data": {
            "id": target_user.id,
            "username": target_user.username,
            "role": nouvelle_role
        }
    }


@admin_router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Supprimer un utilisateur et purger toutes ses données"""
    
    user = require_admin(db, session_token)
    
    # Vérifier que l'admin ne supprime pas lui-même
    if user.id == user_id:
        raise HTTPException(status_code=400, detail="Vous ne pouvez pas vous supprimer vous-même")
    
    target_user = db.query(User).filter(User.id == user_id).first()
    if not target_user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    
    from App.includes.models import TerrainReservation, Billet, Paiement, Feedback, Session
    
    # Supprimer dans cet ordre pour respecter les contraintes de clés étrangères
    # 1. Sessions d'abord (contrainte FK vers users)
    db.query(Session).filter(Session.user_id == user_id).delete()
    
    # 2. Données associées
    db.query(TerrainReservation).filter(TerrainReservation.user_id == user_id).delete()
    db.query(Billet).filter(Billet.user_id == user_id).delete() if hasattr(Billet, 'user_id') else None
    db.query(Paiement).filter(Paiement.user_id == user_id).delete() if hasattr(Paiement, 'user_id') else None
    db.query(Feedback).filter(Feedback.user_id == user_id).delete() if hasattr(Feedback, 'user_id') else None
    
    # 3. Supprimer l'utilisateur
    db.delete(target_user)
    db.commit()
    
    return {
        "success": True,
        "message": f"Utilisateur {target_user.username} et toutes ses données ont été supprimés"
    }


# === ROUTES MATCHS ADMIN ===

@admin_router.get("/matchs")
async def get_all_matchs(
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Récupérer tous les matchs"""
    
    user = require_admin(db, session_token)
    
    from App.includes.models import Match
    
    matchs = db.query(Match).order_by(Match.date_match.desc()).all()
    
    return {
        "success": True,
        "total": len(matchs),
        "data": [
            {
                "id": m.id,
                "nom": m.nom,
                "equipe_1": m.equipe_1,
                "equipe_2": m.equipe_2,
                "date_match": m.date_match.isoformat() if m.date_match else None,
                "localisation": m.localisation,
                "description": m.description,
                "image_url": m.image_url,
                "created_at": m.created_at.isoformat() if m.created_at else None
            }
            for m in matchs
        ]
    }


@admin_router.post("/matchs")
async def admin_create_match(
    nom: str = Form(...),
    equipe_1: str = Form(...),
    equipe_2: str = Form(...),
    date_match: str = Form(...),
    description: str = Form(""),
    localisation: str = Form(""),
    image_url: str = Form(""),
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Créer un nouveau match"""
    
    user = require_admin(db, session_token)
    
    from App.includes.models import Match
    
    try:
        # Parser la date
        date_match_obj = datetime.fromisoformat(date_match)
    except ValueError:
        raise HTTPException(status_code=400, detail="Format de date invalide. Utilisez: YYYY-MM-DDTHH:MM:SS")
    
    # Créer le match
    new_match = Match(
        nom=nom,
        equipe_1=equipe_1,
        equipe_2=equipe_2,
        date_match=date_match_obj,
        description=description,
        localisation=localisation,
        image_url=image_url
    )
    
    try:
        db.add(new_match)
        db.commit()
        db.refresh(new_match)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Erreur lors de la création du match: {str(e)}")
    
    return {
        "success": True,
        "message": f"Match {nom} créé avec succès",
        "match": {
            "id": new_match.id,
            "nom": new_match.nom,
            "equipe_1": new_match.equipe_1,
            "equipe_2": new_match.equipe_2,
            "date_match": new_match.date_match.isoformat(),
            "localisation": new_match.localisation,
            "image_url": new_match.image_url
        }
    }


@admin_router.put("/matchs/{match_id}")
async def admin_update_match(
    match_id: int,
    nom: str = Form(...),
    equipe_1: str = Form(...),
    equipe_2: str = Form(...),
    date_match: str = Form(...),
    description: str = Form(""),
    localisation: str = Form(""),
    image_url: str = Form(""),
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Modifier un match"""
    
    user = require_admin(db, session_token)
    
    from App.includes.models import Match
    
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match non trouvé")
    
    try:
        date_match_obj = datetime.fromisoformat(date_match)
    except ValueError:
        raise HTTPException(status_code=400, detail="Format de date invalide. Utilisez: YYYY-MM-DDTHH:MM:SS")
    
    match.nom = nom
    match.equipe_1 = equipe_1
    match.equipe_2 = equipe_2
    match.date_match = date_match_obj
    match.description = description
    match.localisation = localisation
    match.image_url = image_url
    
    try:
        db.commit()
        db.refresh(match)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Erreur lors de la modification: {str(e)}")
    
    return {
        "success": True,
        "message": f"Match {nom} modifié avec succès",
        "match": {
            "id": match.id,
            "nom": match.nom,
            "equipe_1": match.equipe_1,
            "equipe_2": match.equipe_2,
            "date_match": match.date_match.isoformat(),
            "localisation": match.localisation,
            "image_url": match.image_url
        }
    }


@admin_router.delete("/matchs/{match_id}")
async def admin_delete_match(
    match_id: int,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Supprimer un match (supprime aussi les billeteries et billets associés)"""
    
    user = require_admin(db, session_token)
    
    from App.includes.models import Match
    
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match non trouvé")
    
    match_nom = match.nom
    
    try:
        db.delete(match)
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Erreur lors de la suppression: {str(e)}")
    
    return {
        "success": True,
        "message": f"Match {match_nom} et tous ses billets ont été supprimés"
    }


# === ROUTES ADMIN REPORTS ===

@admin_router.get("/reports")
async def get_reports(
    period: str = "month",
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """
    Endpoint pour obtenir les données détaillées des rapports
    Periods: week, month, quarter, year
    """
    user = require_admin(db, session_token)
    
    from App.includes.models import TerrainReservation, User, Terrain, Paiement
    from datetime import datetime, timedelta
    from sqlalchemy import func
    
    try:
        # Déterminer la période
        now = datetime.utcnow()
        if period == "week":
            start_date = now - timedelta(days=7)
        elif period == "month":
            start_date = now - timedelta(days=30)
        elif period == "quarter":
            start_date = now - timedelta(days=90)
        else:  # year
            start_date = now - timedelta(days=365)
        
        # === REVENUE REPORT ===
        revenue_data = db.query(func.sum(Paiement.montant)).filter(
            Paiement.statut == "complete",
            Paiement.date_confirmation >= start_date
        ).scalar() or 0
        
        reservations_count = db.query(TerrainReservation).filter(
            TerrainReservation.date_debut >= start_date,
            TerrainReservation.statut.in_(['confirmee', 'payee'])
        ).count()
        
        avg_revenue = float(revenue_data) / reservations_count if reservations_count > 0 else 0
        
        # === TERRAIN USAGE ===
        terrain_usage = db.query(
            Terrain.nom,
            func.count(TerrainReservation.id).label('count'),
            func.sum(Paiement.montant).label('total_revenue')
        ).outerjoin(TerrainReservation, Terrain.id == TerrainReservation.terrain_id).outerjoin(
            Paiement, TerrainReservation.id == Paiement.reservation_id
        ).filter(
            TerrainReservation.date_debut >= start_date
        ).group_by(Terrain.id, Terrain.nom).order_by(
            func.count(TerrainReservation.id).desc()
        ).limit(10).all()
        
        terrain_usage_data = [
            {
                "nom": t[0],
                "reservations": int(t[1]) if t[1] else 0,
                "revenue": float(t[2]) if t[2] else 0
            }
            for t in terrain_usage
        ]
        
        # Calculer le taux moyen d'utilisation
        if terrain_usage_data:
            avg_usage = sum([t['reservations'] for t in terrain_usage_data]) / len(terrain_usage_data)
        else:
            avg_usage = 0
        
        # === USER STATS ===
        new_users = db.query(User).filter(
            User.created_at >= start_date
        ).count()
        
        active_users = db.query(User).filter(
            User.is_active == True
        ).count()
        
        users_with_reservations = db.query(func.count(func.distinct(TerrainReservation.user_id))).filter(
            TerrainReservation.date_debut >= start_date
        ).scalar() or 0
        
        retention_rate = (users_with_reservations / active_users * 100) if active_users > 0 else 0
        
        return {
            "success": True,
            "data": {
                "period": period,
                "revenue": {
                    "total": float(revenue_data),
                    "count": reservations_count,
                    "average": float(avg_revenue),
                    "devise": "XOF"
                },
                "terrain_usage": {
                    "items": terrain_usage_data,
                    "avg_usage_rate": float(avg_usage)
                },
                "user_stats": {
                    "new_users": new_users,
                    "active_users": active_users,
                    "retention_rate": float(retention_rate)
                }
            }
        }
    except Exception as e:
        logger.error(f"Error getting reports: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }


# === ROUTES ADMIN NOTIFICATIONS ===

@admin_router.get("/notification-counts")
async def get_admin_notification_counts(
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """
    Endpoint pour obtenir les comptes de notifications pour l'administrateur
    Retourne les nombres de:
    - réservations en attente de paiement
    - billets en attente de paiement
    - feedbacks non lus
    """
    user = require_admin(db, session_token)
    
    try:
        from App.includes.models import TerrainReservation, Feedback, Paiement
        
        # Compter les réservations en attente de paiement
        unread_reservations = db.query(Paiement).filter(
            Paiement.reservation_id.isnot(None),
            Paiement.statut == 'en_attente'
        ).count()
        
        # Compter les billets en attente de paiement
        unread_tickets = db.query(Paiement).filter(
            Paiement.billet_id.isnot(None),
            Paiement.statut == 'en_attente'
        ).count()
        
        # Compter les feedbacks non lus
        unread_feedbacks = db.query(Feedback).filter(
            Feedback.statut == 'non_lu'
        ).count()
        
        return {
            "success": True,
            "data": {
                "unread_reservations": unread_reservations,
                "unread_tickets": unread_tickets,
                "unread_feedbacks": unread_feedbacks
            }
        }
    except Exception as e:
        logger.error(f"Error getting admin notification counts: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }


# Exporter le router admin
__all__ = ["admin_router"]
