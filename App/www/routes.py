"""
Routes étendues pour l'API FastAPI
Terrains, réservations, paiements, billeterie et feedback
"""
from fastapi import APIRouter, Depends, HTTPException, Cookie, Response
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from pydantic import BaseModel
from typing import Optional, List
from App.www.database import get_db
from App.services.auth import AuthService
from App.services.security import SecurityService, PasswordValidator
from App.includes.models import User, PasswordResetToken
from App.services.reservation import terrain_service, reservation_service
from App.services.payment import payment_service, ticket_service
from App.www.config import settings
import logging

logger = logging.getLogger(__name__)

# Créer les routers
router = APIRouter()

# === MODÈLES PYDANTIC POUR L'AUTH ===

class RegisterRequest(BaseModel):
    nom: str
    prenom: Optional[str] = None
    username: str
    email: str
    phone: str
    password: str
    # New fields from redesigned form
    title: Optional[str] = None  # Mme, M
    date_of_birth: Optional[str] = None  # YYYY-MM-DD
    # Address fields
    address: Optional[str] = None
    address2: Optional[str] = None
    postcode: Optional[str] = None
    town: Optional[str] = None
    country: Optional[str] = None
    # Preferences
    email_newsletter: Optional[bool] = False
    sms_newsletter: Optional[bool] = False

class LoginRequest(BaseModel):
    email: str
    password: str

class PaymentRequest(BaseModel):
    montant: float
    methode: str
    reservation_id: Optional[int] = None
    billet_id: Optional[int] = None
    conflicting_reservation_id: Optional[int] = None  # ID de l'ancienne réservation à marquer comme non_payée

class DecryptRequest(BaseModel):
    encrypted_value: str

class ReservationRequest(BaseModel):
    terrain_id: int
    date_debut: str
    date_fin: str
    nombre_personnes: int = 1
    notes: str = ""

class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str

class UpdateProfileRequest(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None

class UpdateEmailRequest(BaseModel):
    new_email: str
    password: str

class UpdatePhoneRequest(BaseModel):
    new_phone: str
    password: str

class ForgotPasswordRequest(BaseModel):
    email: str

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str


# === HELPER POUR ENCRYPTION DES DONNÉES UTILISATEUR ===

def format_user_response(user):
    """
    Formatter les données utilisateur avec chiffrement des champs sensibles
    Email et téléphone sont chiffrés dans la réponse
    """
    try:
        return {
            "id": user.id,
            "email": SecurityService.encrypt_field(user.email),
            "username": user.username,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "phone": SecurityService.encrypt_field(user.phone),
            "is_active": user.is_active,
            "is_verified": user.is_verified,
            "role": getattr(user, 'role', 'USER')
        }
    except Exception as e:
        logger.error(f"[ERROR] Erreur lors du formatage de la réponse utilisateur: {e}")
        raise

# === ROUTES AUTHENTIFICATION ===

@router.post("/auth/register")
async def register(request: RegisterRequest, db: Session = Depends(get_db), response: Response = None):
    """Enregistrer un nouvel utilisateur"""
    
    success, message, user = AuthService.register_user(
        db=db,
        email=request.email,
        phone=request.phone,
        first_name=request.prenom or "",  # prenom is the given name (first_name)
        last_name=request.nom,  # nom is the surname (last_name)
        username=request.username,
        password=request.password,
        # New fields
        title=request.title,
        date_of_birth=request.date_of_birth,
        address=request.address,
        address2=request.address2,
        postcode=request.postcode,
        town=request.town,
        country=request.country,
        email_newsletter=request.email_newsletter,
        sms_newsletter=request.sms_newsletter
    )
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {
        "success": True,
        "message": message,
        "user": format_user_response(user)
    }


@router.post("/auth/login")
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    """Connexion utilisateur"""
    
    logger.info(f"[AUTH] Tentative login pour: {request.email}")
    
    try:
        success, message, user = AuthService.login_user(
            db=db,
            username_or_email=request.email,
            password=request.password
        )
        
        logger.info(f"[STATS] Login result: success={success}, user={user}")
        
        if not success:
            logger.warning(f"[FAIL] Login échoué: {message}")
            raise HTTPException(status_code=401, detail=message)
        
        logger.info(f"[OK] Authentification réussie pour {user.username}")
        
        # Créer une session
        session = AuthService.create_session(
            db=db,
            user_id=user.id,
            ip_address="",
            user_agent=""
        )
        
        logger.info(f"[SESSION] Session créée: {session is not None}")
        
        if not session:
            logger.error(f"[ERROR] Impossible de créer une session pour {user.id}")
            raise HTTPException(status_code=500, detail="Erreur lors de la création de la session")
        
        # Formater la réponse utilisateur
        try:
            user_data = format_user_response(user)
            logger.info(f"[OK] Réponse utilisateur formatée")
        except Exception as format_error:
            logger.error(f"[ERROR] Erreur formatage réponse: {format_error}", exc_info=True)
            raise HTTPException(status_code=500, detail=f"Erreur formatage: {str(format_error)}")
        
        # Créer la réponse avec le cookie
        response_data = {
            "success": True,
            "message": message,
            "user": user_data
        }
        
        # Créer une JSONResponse avec le cookie
        response = JSONResponse(content=response_data)
        response.set_cookie(
            key=settings.session_cookie_name,
            value=session.session_token,
            httponly=True,
            secure=True,  # Requis pour HTTPS (Nginx proxy ajoute X-Forwarded-Proto)
            samesite="lax",
            max_age=86400,  # 24 heures
            path="/"
        )
        
        logger.info(f"[SUCCESS] Réponse login envoyée avec succès pour {user.email}")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[ERROR] Erreur non gérée dans login: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erreur serveur: {str(e)}")


@router.post("/auth/logout")
async def logout(
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db),
    response: Response = None
):
    """Déconnexion utilisateur"""
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    # Supprimer la session en BD
    AuthService.invalidate_session(db, session_token)
    
    # Supprimer le cookie
    if response:
        response.delete_cookie(key=settings.session_cookie_name)
    
    return {"success": True, "message": "Déconnexion réussie"}


@router.get("/auth/me")
async def get_current_user(
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Récupérer l'utilisateur courant"""
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    return {
        "success": True,
        "user": format_user_response(user)
    }


@router.post("/auth/decrypt-field")
async def decrypt_field(
    request: DecryptRequest,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Déchiffrer un champ sensible pour affichage temporaire dans le modal"""
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    if not request.encrypted_value:
        raise HTTPException(status_code=400, detail="Valeur chiffrée requise")
    
    try:
        decrypted_value = SecurityService.decrypt_field(request.encrypted_value)
        return {
            "success": True,
            "decrypted_value": decrypted_value
        }
    except Exception as e:
        logger.error(f"Erreur lors du déchiffrement: {e}")
        raise HTTPException(status_code=400, detail="Erreur lors du déchiffrement")


# === ROUTES RÉINITIALISATION MOT DE PASSE ===

@router.post("/auth/forgot-password")
async def forgot_password(request: ForgotPasswordRequest, db: Session = Depends(get_db)):
    """
    Demander la réinitialisation du mot de passe
    Génère un token valide 24h et le retourne
    """
    
    try:
        logger.info(f"[AUTH] Demande de réinitialisation pour: {request.email}")
        
        # Chercher l'utilisateur
        user = db.query(User).filter(
            (User.email == request.email) | (User.username == request.email)
        ).first()
        
        if not user:
            # Pour la sécurité, on retourne un message générique
            return {
                "success": True,
                "message": "Si cet email existe, un lien de réinitialisation a été envoyé (simulé)",
                "reset_link": None
            }
        
        # Invalider les anciens tokens
        from datetime import timezone as tz_mod
        
        db.query(PasswordResetToken).filter(
            PasswordResetToken.user_id == user.id,
            PasswordResetToken.is_used == False
        ).delete()
        db.commit()
        
        # Générer un nouveau token valide 24h
        token = SecurityService.generate_secure_token(32)
        expires_at = datetime.utcnow() + timedelta(hours=24)
        
        reset_token = PasswordResetToken(
            user_id=user.id,
            token=token,
            expires_at=expires_at
        )
        db.add(reset_token)
        db.commit()
        
        logger.info(f"[OK] Token généré pour {user.email}")
        
        # En production, envoyer un email avec le lien
        # Pour la démo, retourner le lien directement
        return {
            "success": True,
            "message": "Un lien de réinitialisation a été généré",
            "reset_link": f"/reset-password?token={token}",
            "test_mode": True
        }
        
    except Exception as e:
        logger.error(f"[ERROR] Erreur forgot-password: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erreur serveur: {str(e)}")


@router.post("/auth/reset-password")
async def reset_password(request: ResetPasswordRequest, db: Session = Depends(get_db)):
    """
    Réinitialiser le mot de passe avec un token valide
    """
    
    try:
        logger.info(f"[AUTH] Demande de réinitialisation de mot de passe")
        
        # Chercher le token
        reset_token = db.query(PasswordResetToken).filter(
            PasswordResetToken.token == request.token,
            PasswordResetToken.is_used == False
        ).first()
        
        if not reset_token:
            logger.warning(f"[FAIL] Token invalide ou déjà utilisé")
            raise HTTPException(status_code=400, detail="Token invalide ou expiré")
        
        # Vérifier l'expiration
        if datetime.utcnow() > reset_token.expires_at:
            logger.warning(f"[FAIL] Token expiré")
            raise HTTPException(status_code=400, detail="Le token a expiré (24h max)")
        
        # Valider le nouveau mot de passe
        is_valid, message = PasswordValidator.validate(request.new_password)
        if not is_valid:
            raise HTTPException(status_code=400, detail=message)
        
        # Chercher l'utilisateur
        user = db.query(User).filter(User.id == reset_token.user_id).first()
        if not user:
            raise HTTPException(status_code=400, detail="Utilisateur non trouvé")
        
        # Mettre à jour le mot de passe
        user.password_hash = SecurityService.hash_password(request.new_password)
        user.updated_at = datetime.utcnow()
        
        # Marquer le token comme utilisé
        reset_token.is_used = True
        reset_token.used_at = datetime.utcnow()
        
        db.commit()
        
        logger.info(f"[OK] Mot de passe réinitialisé pour {user.email}")
        
        return {
            "success": True,
            "message": "Mot de passe réinitialisé avec succès. Vous pouvez maintenant vous connecter."
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[ERROR] Erreur reset-password: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erreur serveur: {str(e)}")


# === ROUTES MODIFICATION DE PROFIL ===

@router.post("/auth/profile/update-password")
async def update_password(
    request: ChangePasswordRequest,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Changer le mot de passe de l'utilisateur"""
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    success, message = AuthService.change_password(
        db=db,
        user_id=user.id,
        current_password=request.current_password,
        new_password=request.new_password
    )
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {
        "success": True,
        "message": message
    }


@router.post("/auth/profile/update")
async def update_profile(
    request: UpdateProfileRequest,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Mettre à jour le profil utilisateur (nom, prénom)"""
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    # Vérifier qu'au moins un champ est fourni
    if request.first_name is None and request.last_name is None:
        raise HTTPException(status_code=400, detail="Au moins un champ doit être fourni")
    
    success, message, updated_user = AuthService.update_profile(
        db=db,
        user_id=user.id,
        first_name=request.first_name,
        last_name=request.last_name
    )
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {
        "success": True,
        "message": message,
        "user": format_user_response(updated_user)
    }


@router.post("/auth/profile/update-email")
async def update_email(
    request: UpdateEmailRequest,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Mettre à jour l'email utilisateur"""
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    success, message, updated_user = AuthService.update_email(
        db=db,
        user_id=user.id,
        new_email=request.new_email,
        password=request.password
    )
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {
        "success": True,
        "message": message,
        "user": format_user_response(updated_user)
    }


@router.post("/auth/profile/update-phone")
async def update_phone(
    request: UpdatePhoneRequest,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Mettre à jour le numéro de téléphone utilisateur"""
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    success, message, updated_user = AuthService.update_phone(
        db=db,
        user_id=user.id,
        new_phone=request.new_phone,
        password=request.password
    )
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {
        "success": True,
        "message": message,
        "user": format_user_response(updated_user)
    }


@router.get("/terrains")
async def get_terrains(db: Session = Depends(get_db)):
    """Récupérer tous les terrains disponibles"""
    terrains = terrain_service.get_all_terrains(db)
    return {
        "success": True,
        "data": [
            {
                "id": t.id,
                "nom": t.nom,
                "description": t.description,
                "capacite": t.capacite,
                "prix_par_heure": float(t.prix_par_heure),
                "localisation": t.localisation,
                "type_surface": t.type_surface,
                "image_url": t.image_url,
                "created_at": t.created_at.isoformat() if t.created_at else None
            }
            for t in terrains
        ]
    }


@router.get("/terrains/{terrain_id}")
async def get_terrain(terrain_id: int, db: Session = Depends(get_db)):
    """Récupérer les détails d'un terrain"""
    terrain = terrain_service.get_terrain(db, terrain_id)
    
    if not terrain:
        raise HTTPException(status_code=404, detail="Terrain non trouvé")
    
    return {
        "success": True,
        "data": {
            "id": terrain.id,
            "nom": terrain.nom,
            "description": terrain.description,
            "capacite": terrain.capacite,
            "prix_par_heure": float(terrain.prix_par_heure),
            "localisation": terrain.localisation,
            "type_surface": terrain.type_surface,
            "image_url": terrain.image_url,
            "is_active": terrain.is_active,
            "created_at": terrain.created_at.isoformat() if terrain.created_at else None
        }
    }


# === ROUTES RÉSERVATIONS ===

@router.post("/reservations")
async def create_reservation(
    request: ReservationRequest,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Créer une réservation de terrain"""
    
    # Vérifier la session
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    # Parser les dates
    try:
        date_debut_dt = datetime.fromisoformat(request.date_debut.replace('Z', '+00:00'))
        date_fin_dt = datetime.fromisoformat(request.date_fin.replace('Z', '+00:00'))
    except ValueError:
        raise HTTPException(status_code=400, detail="Format de date invalide (utilisez ISO format)")
    
    # Vérifier la disponibilité et chercher les conflits
    from App.includes.models import Terrain
    terrain = db.query(Terrain).filter(Terrain.id == request.terrain_id).first()
    
    disponible, message, conflicting = reservation_service.check_terrain_disponible(
        db, request.terrain_id, date_debut_dt, date_fin_dt
    )
    
    if not disponible:
        # Retourner les infos du conflit
        conflict_data = None
        if conflicting:
            conflict_data = {
                "id": conflicting.id,
                "terrain_nom": terrain.nom if terrain else "N/A",
                "statut": conflicting.statut,
                "date_debut": conflicting.date_debut.isoformat(),
                "date_fin": conflicting.date_fin.isoformat(),
                "prix_total": float(conflicting.prix_total),
                "nombre_personnes": conflicting.nombre_personnes
            }
        
        return {
            "success": False,
            "message": message,
            "conflict": conflict_data,
            "data": None
        }
    
    # Créer la réservation
    success, message, reservation = reservation_service.create_reservation(
        db=db,
        user_id=user.id,
        terrain_id=request.terrain_id,
        date_debut=date_debut_dt,
        date_fin=date_fin_dt,
        nombre_personnes=request.nombre_personnes,
        notes=request.notes
    )
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    # Ajouter le nom du terrain
    terrain_nom = None
    if reservation.terrain:
        terrain_nom = reservation.terrain.nom
    
    return {
        "success": True,
        "message": message,
        "data": {
            "id": reservation.id,
            "terrain_id": reservation.terrain_id,
            "terrain_nom": terrain_nom,
            "user_id": reservation.user_id,
            "date_debut": reservation.date_debut.isoformat(),
            "date_fin": reservation.date_fin.isoformat(),
            "nombre_personnes": reservation.nombre_personnes,
            "prix_total": float(reservation.prix_total),
            "statut": reservation.statut,
            "created_at": reservation.created_at.isoformat() if reservation.created_at else None
        }
    }


@router.get("/reservations/user/me")
async def get_my_reservations(
    statut: str = None,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Récupérer les réservations de l'utilisateur courant"""
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    reservations = reservation_service.get_user_reservations(
        db=db,
        user_id=user.id,
        statut=statut
    )
    
    return {
        "success": True,
        "data": [
            {
                "id": r.id,
                "terrain_id": r.terrain_id,
                "terrain": {
                    "id": r.terrain.id if r.terrain else None,
                    "nom": r.terrain.nom if r.terrain else "N/A",
                    "prix_par_heure": float(r.terrain.prix_par_heure) if r.terrain else 0
                } if r.terrain else None,
                "user": {
                    "id": r.user.id if r.user else None,
                    "first_name": r.user.first_name if r.user else "N/A",
                    "last_name": r.user.last_name if r.user else "N/A",
                    "email": r.user.email if r.user else "N/A"
                } if r.user else None,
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


@router.post("/reservations/{reservation_id}/confirm")
async def confirm_reservation(
    reservation_id: int,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Confirmer une réservation après paiement"""
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    success, message = reservation_service.confirm_reservation(db, reservation_id)
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {"success": True, "message": message}


@router.post("/reservations/{reservation_id}/cancel")
async def cancel_reservation(
    reservation_id: int,
    reason: str = "",
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Annuler une réservation"""
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    success, message = reservation_service.cancel_reservation(db, reservation_id, reason)
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {"success": True, "message": message}


# === ROUTES PAIEMENTS ===

@router.get("/payments/user/me")
async def get_my_payments(
    statut: str = None,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Récupérer les paiements de l'utilisateur courant"""
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    payments = payment_service.get_user_payments(db=db, user_id=user.id, statut=statut)
    
    return {
        "success": True,
        "data": [
            {
                "id": p.id,
                "reference_transaction": p.reference_transaction,
                "montant": float(p.montant),
                "devise": p.devise,
                "methode": p.methode,
                "statut": p.statut,
                "date_transaction": p.date_transaction.isoformat() if p.date_transaction else None,
                "date_confirmation": p.date_confirmation.isoformat() if p.date_confirmation else None,
                "reservation": {
                    "id": p.reservation.id if p.reservation else None,
                    "terrain_id": p.reservation.terrain_id if p.reservation else None,
                    "date_debut": p.reservation.date_debut.isoformat() if p.reservation else None,
                    "date_fin": p.reservation.date_fin.isoformat() if p.reservation else None,
                    "prix_total": float(p.reservation.prix_total) if p.reservation else None
                } if p.reservation else None,
                "billet": {
                    "id": p.billet.id if p.billet else None,
                    "numero_billet": p.billet.numero_billet if p.billet else None,
                    "prix": float(p.billet.prix) if p.billet else None
                } if p.billet else None
            }
            for p in payments
        ]
    }

@router.post("/payments")
async def create_payment(
    payment_data: PaymentRequest,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Créer un paiement"""
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    # Si pas de reservation_id mais qu'il y a un conflicting_reservation_id, 
    # on doit créer la réservation User 2 avec les mêmes dates que la conflictuelle
    if not payment_data.reservation_id and payment_data.conflicting_reservation_id:
        from App.includes.models import TerrainReservation
        conflicting_res = db.query(TerrainReservation).filter(
            TerrainReservation.id == payment_data.conflicting_reservation_id
        ).first()
        
        if conflicting_res:
            # Créer la réservation User 2 avec les mêmes détails que la réservation conflictuelle
            new_reservation = TerrainReservation(
                user_id=user.id,
                terrain_id=conflicting_res.terrain_id,
                date_debut=conflicting_res.date_debut,
                date_fin=conflicting_res.date_fin,
                nombre_personnes=conflicting_res.nombre_personnes,
                prix_total=conflicting_res.prix_total,
                statut="en_attente",
                notes=f"Créée lors du paiement pour confliter avec réservation {payment_data.conflicting_reservation_id}"
            )
            db.add(new_reservation)
            db.flush()
            payment_data.reservation_id = new_reservation.id
    
    success, message, payment = payment_service.create_payment(
        db=db,
        user_id=user.id,
        montant=payment_data.montant,
        methode=payment_data.methode,
        reservation_id=payment_data.reservation_id,
        billet_id=payment_data.billet_id
    )
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    # Auto-confirm reservation and mark as paid when payment is created successfully
    if payment_data.reservation_id:
        from App.includes.models import TerrainReservation
        reservation = db.query(TerrainReservation).filter(TerrainReservation.id == payment_data.reservation_id).first()
        if reservation and reservation.statut == "en_attente":
            reservation.statut = "payee"
            db.commit()
    
    # Mark the conflicting reservation as non_payee if payment is for a new reservation
    if payment_data.conflicting_reservation_id:
        from App.includes.models import TerrainReservation
        conflicting_reservation = db.query(TerrainReservation).filter(TerrainReservation.id == payment_data.conflicting_reservation_id).first()
        if conflicting_reservation and conflicting_reservation.statut == "en_attente":
            conflicting_reservation.statut = "non_payee"
            db.commit()
    
    return {
        "success": True,
        "message": message,
        "data": {
            "id": payment.id,
            "reference_transaction": payment.reference_transaction,
            "montant": float(payment.montant),
            "methode": payment.methode,
            "statut": payment.statut,
            "date_transaction": payment.date_transaction.isoformat() if payment.date_transaction else None
        }
    }


# === ROUTES BILLETS ===

@router.post("/tickets")
async def create_ticket(
    billeterie_id: int,
    prix: float,
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Créer un billet avec QR code"""
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    success, message, billet = ticket_service.create_ticket(
        db=db,
        user_id=user.id,
        billeterie_id=billeterie_id,
        prix=prix
    )
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {
        "success": True,
        "message": message,
        "data": {
            "id": billet.id,
            "numero_billet": billet.numero_billet,
            "qr_code": billet.qr_code,
            "prix": float(billet.prix),
            "statut": billet.statut,
            "date_achat": billet.date_achat.isoformat() if billet.date_achat else None
        }
    }


@router.get("/tickets/user/me")
async def get_my_tickets(
    session_token: str = Cookie(None, alias=settings.session_cookie_name),
    db: Session = Depends(get_db)
):
    """Récupérer les billets de l'utilisateur courant"""
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Aucune session active")
    
    user = AuthService.verify_session(db, session_token)
    if not user:
        raise HTTPException(status_code=401, detail="Session invalide ou expirée")
    
    billets = ticket_service.get_user_tickets(db=db, user_id=user.id)
    
    return {
        "success": True,
        "data": [
            {
                "id": b.id,
                "numero_billet": b.numero_billet,
                "qr_code": b.qr_code,
                "prix": float(b.prix),
                "statut": b.statut,
                "date_achat": b.date_achat.isoformat() if b.date_achat else None,
                "date_utilisation": b.date_utilisation.isoformat() if b.date_utilisation else None,
                "billeterie": {
                    "id": b.billeterie.id if b.billeterie else None,
                    "type_billet": b.billeterie.type_billet if b.billeterie else None,
                    "prix": float(b.billeterie.prix) if b.billeterie else None
                } if b.billeterie else None,
                "match": {
                    "id": b.billeterie.match.id if b.billeterie and b.billeterie.match else None,
                    "nom": b.billeterie.match.nom if b.billeterie and b.billeterie.match else None,
                    "equipe_1": b.billeterie.match.equipe_1 if b.billeterie and b.billeterie.match else None,
                    "equipe_2": b.billeterie.match.equipe_2 if b.billeterie and b.billeterie.match else None,
                    "date_match": b.billeterie.match.date_match.isoformat() if b.billeterie and b.billeterie.match else None,
                    "localisation": b.billeterie.match.localisation if b.billeterie and b.billeterie.match else None
                } if b.billeterie and b.billeterie.match else None
            }
            for b in billets
        ]
    }


# === ROUTES UTILITAIRES - NOTIFICATIONS ===

@router.get("/user/notification-counts")
async def get_notification_counts(
    response: Response,
    db: Session = Depends(get_db),
    user_email: str = Cookie(None, alias="user_email")
):
    """
    Endpoint pour obtenir les comptes de notifications pour l'utilisateur courant
    Retourne les nombres de:
    - réservations en attente de paiement
    - billets en attente de paiement
    - feedbacks non lus
    """
    if not user_email:
        raise HTTPException(status_code=401, detail="Non authentifié")
    
    try:
        user = db.query(User).filter(User.email == user_email).first()
        if not user:
            raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
        
        from App.includes.models import TerrainReservation, Feedback, Paiement
        
        # Compter les réservations en attente de paiement (avec paiement en_attente)
        unread_reservations = db.query(Paiement).filter(
            Paiement.user_id == user.id,
            Paiement.reservation_id.isnot(None),
            Paiement.statut == 'en_attente'
        ).count()
        
        # Compter les billets en attente de paiement (avec paiement en_attente)
        unread_tickets = db.query(Paiement).filter(
            Paiement.user_id == user.id,
            Paiement.billet_id.isnot(None),
            Paiement.statut == 'en_attente'
        ).count()
        
        # Compter les feedbacks non lus
        unread_feedbacks = db.query(Feedback).filter(
            Feedback.user_id == user.id,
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
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting notification counts: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }


# === ROUTES UTILITAIRES - DÉCRYPTION ===

@router.post("/utils/decrypt")
async def decrypt_data(request: DecryptRequest):
    """
    Endpoint utilitaire pour décrypter une valeur chiffrée
    Utilisé par les clients pour décrypter les champs sensibles reçus de l'API
    
    Usage:
    POST /api/v1/utils/decrypt
    Body: {"encrypted_value": "Z0FBQUFBQnBvRHcwVVdEV1..."}
    """
    if not request.encrypted_value:
        return {"success": False, "error": "Aucune valeur à décrypter"}
    
    try:
        decrypted = SecurityService.decrypt_field(request.encrypted_value)
        return {
            "success": True,
            "decrypted": decrypted
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Impossible de décrypter: {str(e)}"
        }


# Exporter le router
__all__ = ["router"]
