"""
Service d'authentification et gestion des sessions
Authentification, vérification de profil, et gestion des sessions
"""
from sqlalchemy.orm import Session
from typing import Optional, Tuple
from datetime import datetime, timedelta, timezone
from App.includes.models import User, Session as SessionModel
from App.services.security import SecurityService, PasswordValidator, RateLimiter
from App.www.config import settings
import logging

logger = logging.getLogger(__name__)


class AuthService:
    """Service d'authentification centralisé"""
    
    @staticmethod
    def register_user(
        db: Session,
        email: str,
        phone: str,
        first_name: str,
        last_name: str,
        username: str,
        password: str,
        title: Optional[str] = None,
        date_of_birth: Optional[str] = None,
        address: Optional[str] = None,
        address2: Optional[str] = None,
        postcode: Optional[str] = None,
        town: Optional[str] = None,
        country: Optional[str] = None,
        email_newsletter: bool = False,
        sms_newsletter: bool = False
    ) -> Tuple[bool, str, Optional[User]]:
        """
        Enregistrer un nouvel utilisateur
        Retourne (succès, message, utilisateur)
        """
        
        # Vérification du débit (prévention des attaques)
        if RateLimiter.is_rate_limited(f"register_{email}", max_attempts=5, time_window_seconds=3600):
            return False, "Trop de tentatives d'inscription. Réessayez plus tard.", None
        
        # Vérifier les champs obligatoires (last_name/prenom est optionnel)
        if not all([email, first_name, username, password, phone]):
            return False, "Tous les champs obligatoires doivent être remplis", None
        
        # Valider le format email basique
        if "@" not in email or "." not in email:
            return False, "Format d'email invalide", None
        
        # Valider le téléphone (format simple)
        if not phone.replace("+", "").replace("-", "").replace(" ", "").isdigit():
            return False, "Numéro de téléphone invalide", None
        
        # Valider le mot de passe
        is_valid, message = PasswordValidator.validate(password)
        if not is_valid:
            return False, message, None
        
        # Vérifier si l'email existe déjà
        existing_email = db.query(User).filter(User.email == email).first()
        if existing_email:
            return False, "Cet email est déjà utilisé", None
        
        # Vérifier si le téléphone existe déjà
        existing_phone = db.query(User).filter(User.phone == phone).first()
        if existing_phone:
            return False, "Ce numéro de téléphone est déjà utilisé", None
        
        # Vérifier si le username existe déjà
        existing_username = db.query(User).filter(User.username == username).first()
        if existing_username:
            return False, "Ce nom d'utilisateur est déjà utilisé", None
        
        try:
            # Créer le nouvel utilisateur
            hashed_password = SecurityService.hash_password(password)
            
            new_user = User(
                email=email,
                phone=phone,
                first_name=first_name,
                last_name=last_name,
                username=username,
                password_hash=hashed_password,
                is_active=True,
                is_verified=False,
                # New profile fields
                title=title,
                date_of_birth=date_of_birth,
                # Address fields
                address=address,
                address2=address2,
                postcode=postcode,
                town=town,
                country=country,
                # Preferences
                email_newsletter=email_newsletter,
                sms_newsletter=sms_newsletter
            )
            
            db.add(new_user)
            db.commit()
            db.refresh(new_user)
            
            logger.info(f"Nouvel utilisateur créé: {username}")
            return True, "Inscription réussie. Vérifiez votre email.", new_user
            
        except Exception as e:
            db.rollback()
            logger.error(f"Erreur lors de l'inscription: {e}")
            return False, "Erreur lors de l'inscription. Réessayez.", None
    
    @staticmethod
    def login_user(
        db: Session,
        username_or_email: str,
        password: str
    ) -> Tuple[bool, str, Optional[User]]:
        """
        Authentifier un utilisateur
        Retourne (succès, message, utilisateur)
        """
        
        # Rate limiting par IP/identifiant (max 5 tentatives en 15 minutes)
        if RateLimiter.is_rate_limited(f"login_{username_or_email}", max_attempts=5, time_window_seconds=900):
            logger.warning(f"⛔ Rate limit dépassé pour {username_or_email}")
            return False, "Trop de tentatives de connexion. Réessayez dans 15 minutes.", None
        
        if not username_or_email or not password:
            logger.warning(f"[FAIL] Identifiants manquants pour {username_or_email}")
            return False, "Identifiant et mot de passe requis", None
        
        try:
            logger.info(f"[SEARCH] Tentative de connexion pour: {username_or_email}")
            
            # Chercher l'utilisateur par username ou email
            user = db.query(User).filter(
                (User.username == username_or_email) | (User.email == username_or_email)
            ).first()
            
            if not user:
                logger.warning(f"[FAIL] Utilisateur inexistant: {username_or_email}")
                return False, "Identifiant ou mot de passe incorrect", None
            
            logger.info(f"[OK] Utilisateur trouvé: {user.username}")
            
            # Vérifier si le compte est actif
            if not user.is_active:
                logger.warning(f"[FAIL] Compte inactif: {username_or_email}")
                return False, "Ce compte a été désactivé", None
            
            logger.info(f"[OK] Compte actif")
            
            # Vérifier le mot de passe
            password_valid = SecurityService.verify_password(password, user.password_hash)
            logger.info(f"[PASSWORD] Vérification mot de passe: {password_valid}")
            
            if not password_valid:
                logger.warning(f"[FAIL] Mauvais mot de passe pour: {username_or_email}")
                return False, "Identifiant ou mot de passe incorrect", None
            
            # Mettre à jour la date de dernère connexion
            user.last_login = datetime.now(timezone.utc)
            db.commit()
            logger.info(f"[OK] Dernière connexion mise à jour")
            
            # Réinitialiser le rate limiter
            RateLimiter.reset(f"login_{username_or_email}")
            
            logger.info(f"[SUCCESS] Connexion réussie: {username_or_email}")
            return True, "Connexion réussie", user
            
        except Exception as e:
            logger.error(f"[ERROR] Erreur lors de la connexion: {str(e)}", exc_info=True)
            return False, f"Erreur: {str(e)}", None
    
    @staticmethod
    def create_session(
        db: Session,
        user_id: int,
        ip_address: str = "",
        user_agent: str = ""
    ) -> Optional[SessionModel]:
        """Créer une nouvelle session pour un utilisateur"""
        
        try:
            # Générer un token de session sécurisé
            session_token = SecurityService.generate_session_token()
            
            # Calculer la date d'expiration
            expires_at = datetime.now(timezone.utc) + timedelta(
                minutes=settings.session_timeout_minutes
            )
            
            # Créer la session
            session = SessionModel(
                user_id=user_id,
                session_token=session_token,
                ip_address=ip_address,
                user_agent=user_agent,
                is_active=True,
                expires_at=expires_at
            )
            
            db.add(session)
            db.commit()
            db.refresh(session)
            
            logger.info(f"Session créée pour l'utilisateur {user_id}")
            return session
            
        except Exception as e:
            db.rollback()
            logger.error(f"Erreur lors de la création de la session: {e}")
            return None
    
    @staticmethod
    def verify_session(db: Session, session_token: str) -> Optional[User]:
        """
        Vérifier une session et retourner l'utilisateur associé
        Gère aussi l'expiration et la réactivation de la session
        """
        
        try:
            session = db.query(SessionModel).filter(
                SessionModel.session_token == session_token,
                SessionModel.is_active == True
            ).first()
            
            if not session:
                logger.warning(f"Session invalide ou inactive: {session_token[:20]}...")
                return None
            
            # Vérifier l'expiration - gérer les datetimes timezone-naive et aware
            now = datetime.now(timezone.utc)
            expires_at = session.expires_at
            
            # Si expires_at est timezone-naive, le rendre timezone-aware
            if expires_at.tzinfo is None:
                expires_at = expires_at.replace(tzinfo=timezone.utc)
            
            if now > expires_at:
                session.is_active = False
                db.commit()
                logger.info(f"Session expirée: {session_token[:20]}...")
                return None
            
            # Vérifier l'inactivité (timeout de 15 min)
            inactivity_timeout = datetime.now(timezone.utc) - timedelta(
                minutes=settings.session_timeout_minutes
            )
            
            last_activity = session.last_activity
            if last_activity.tzinfo is None:
                last_activity = last_activity.replace(tzinfo=timezone.utc)
            
            if last_activity < inactivity_timeout:
                session.is_active = False
                db.commit()
                logger.info(f"Session inactive: {session_token[:20]}...")
                return None
            
            # Mettre à jour la dernière activité
            session.last_activity = now
            db.commit()
            
            # Retourner l'utilisateur associé
            user = db.query(User).filter(User.id == session.user_id).first()
            return user
            
        except Exception as e:
            logger.error(f"Erreur lors de la vérification de la session: {e}")
            return None
    
    @staticmethod
    def invalidate_session(db: Session, session_token: str) -> bool:
        """Invalider une session (déconnexion)"""
        try:
            session = db.query(SessionModel).filter(
                SessionModel.session_token == session_token
            ).first()
            
            if session:
                session.is_active = False
                db.commit()
                logger.info(f"Session invalidée: {session_token[:20]}...")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Erreur lors de l'invalidation de la session: {e}")
            return False
    
    @staticmethod
    def change_password(
        db: Session,
        user_id: int,
        current_password: str,
        new_password: str
    ) -> Tuple[bool, str]:
        """
        Changer le mot de passe d'un utilisateur
        Retourne (succès, message)
        """
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return False, "Utilisateur non trouvé"
            
            # Vérifier le mot de passe actuel
            if not SecurityService.verify_password(current_password, user.password_hash):
                return False, "Mot de passe actuel incorrect"
            
            # Valider le nouveau mot de passe
            is_valid, message = PasswordValidator.validate(new_password)
            if not is_valid:
                return False, message
            
            # Vérifier que le nouveau mot de passe est différent
            if SecurityService.verify_password(new_password, user.password_hash):
                return False, "Le nouveau mot de passe doit être différent du mot de passe actuel"
            
            # Mettre à jour le mot de passe
            user.password_hash = SecurityService.hash_password(new_password)
            user.updated_at = datetime.now(timezone.utc)
            db.commit()
            
            logger.info(f"Mot de passe changé pour l'utilisateur {user_id}")
            return True, "Mot de passe changé avec succès"
            
        except Exception as e:
            db.rollback()
            logger.error(f"Erreur lors du changement de mot de passe: {e}")
            return False, "Erreur lors du changement de mot de passe"
    
    @staticmethod
    def update_profile(
        db: Session,
        user_id: int,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None
    ) -> Tuple[bool, str, Optional[User]]:
        """
        Mettre à jour le profil utilisateur (nom, prénom)
        Retourne (succès, message, utilisateur)
        """
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return False, "Utilisateur non trouvé", None
            
            # Vérifier que les champs fournis ne sont pas vides
            if first_name is not None:
                if not first_name.strip():
                    return False, "Le prénom ne peut pas être vide", None
                user.first_name = first_name.strip()
            
            if last_name is not None:
                if not last_name.strip():
                    return False, "Le nom ne peut pas être vide", None
                user.last_name = last_name.strip()
            
            user.updated_at = datetime.now(timezone.utc)
            db.commit()
            db.refresh(user)
            
            logger.info(f"Profil mis à jour pour l'utilisateur {user_id}")
            return True, "Profil mis à jour avec succès", user
            
        except Exception as e:
            db.rollback()
            logger.error(f"Erreur lors de la mise à jour du profil: {e}")
            return False, "Erreur lors de la mise à jour du profil", None
    
    @staticmethod
    def update_email(
        db: Session,
        user_id: int,
        new_email: str,
        password: str
    ) -> Tuple[bool, str, Optional[User]]:
        """
        Mettre à jour l'email utilisateur
        Retourne (succès, message, utilisateur)
        """
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return False, "Utilisateur non trouvé", None
            
            # Valider le nouveau email
            if "@" not in new_email or "." not in new_email:
                return False, "Format d'email invalide", None
            
            # Vérifier le mot de passe
            if not SecurityService.verify_password(password, user.password_hash):
                return False, "Mot de passe incorrect", None
            
            # Vérifier que le nouvel email n'existe pas
            existing_email = db.query(User).filter(
                User.email == new_email,
                User.id != user_id
            ).first()
            if existing_email:
                return False, "Cet email est déjà utilisé par un autre utilisateur", None
            
            # Mettre à jour l'email et marquer comme non vérifié
            user.email = new_email
            user.is_verified = False
            user.updated_at = datetime.now(timezone.utc)
            db.commit()
            db.refresh(user)
            
            logger.info(f"Email mis à jour pour l'utilisateur {user_id}")
            return True, "Email mis à jour avec succès. Vérifiez votre nouveau email.", user
            
        except Exception as e:
            db.rollback()
            logger.error(f"Erreur lors de la mise à jour de l'email: {e}")
            return False, "Erreur lors de la mise à jour de l'email", None
    
    @staticmethod
    def update_phone(
        db: Session,
        user_id: int,
        new_phone: str,
        password: str
    ) -> Tuple[bool, str, Optional[User]]:
        """
        Mettre à jour le numéro de téléphone utilisateur
        Retourne (succès, message, utilisateur)
        """
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return False, "Utilisateur non trouvé", None
            
            # Valider le numéro de téléphone
            if not new_phone.replace("+", "").replace("-", "").replace(" ", "").isdigit():
                return False, "Numéro de téléphone invalide", None
            
            # Vérifier le mot de passe
            if not SecurityService.verify_password(password, user.password_hash):
                return False, "Mot de passe incorrect", None
            
            # Vérifier que le nouveau téléphone n'existe pas
            existing_phone = db.query(User).filter(
                User.phone == new_phone,
                User.id != user_id
            ).first()
            if existing_phone:
                return False, "Ce numéro de téléphone est déjà utilisé par un autre utilisateur", None
            
            # Mettre à jour le téléphone et marquer comme non vérifié
            user.phone = new_phone
            user.is_phone_verified = False
            user.updated_at = datetime.now(timezone.utc)
            db.commit()
            db.refresh(user)
            
            logger.info(f"Téléphone mis à jour pour l'utilisateur {user_id}")
            return True, "Numéro de téléphone mis à jour avec succès", user
            
        except Exception as e:
            db.rollback()
            logger.error(f"Erreur lors de la mise à jour du téléphone: {e}")
            return False, "Erreur lors de la mise à jour du téléphone", None


# Instance globale du service d'authentification
auth_service = AuthService()
