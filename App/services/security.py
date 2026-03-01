"""
Service de sécurité et d'authentification
Hachage, validation, tokens JWT et gestion des sessions
"""
from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Tuple
from jose import JWTError, jwt
from functools import lru_cache
import secrets
import hashlib
import hmac
import json
import base64
from cryptography.fernet import Fernet
from App.www.config import settings
import logging

logger = logging.getLogger(__name__)

# Configuration du hachage de mot de passe
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12  # Itérations élevées pour la sécurité
)


class SecurityService:
    """Service centralisé de sécurité"""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """
        Hacher un mot de passe avec bcrypt
        Longueur minimale vérifiée: 8 caractères
        Bcrypt limite à 72 bytes - troncature automatique si nécessaire
        """
        if not password or len(password) < 8:
            raise ValueError("Le mot de passe doit contenir au minimum 8 caractères")
        # Tronquer à 72 bytes pour bcrypt
        truncated = password[:72]
        return pwd_context.hash(truncated)
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Vérifier un mot de passe contre son hash
        Tronque à 72 bytes pour bcrypt"""
        try:
            # Tronquer à 72 bytes pour bcrypt
            truncated = plain_password[:72]
            return pwd_context.verify(truncated, hashed_password)
        except Exception as e:
            logger.error(f"Erreur lors de la vérification du mot de passe: {e}")
            return False
    
    @staticmethod
    def generate_secure_token(length: int = 32) -> str:
        """
        Générer un token cryptographiquement sécurisé
        Utilisé pour les tokens de réinitialisation, de vérification, etc.
        """
        return secrets.token_urlsafe(length)
    
    @staticmethod
    def generate_session_token(length: int = 64) -> str:
        """Générer un token de session sécurisé"""
        return secrets.token_hex(length)
    
    @staticmethod
    def _get_encryption_key() -> str:
        """Obtenir la clé de chiffrement Fernet basée sur le secret_key"""
        # Dériver une clé Fernet (URL-safe base64 encodée) à partir du secret_key
        # Utiliser HMAC pour créer une clé stable et reproductible
        key_material = hashlib.sha256(settings.secret_key.encode()).digest()
        fernet_key = base64.urlsafe_b64encode(key_material)
        return fernet_key.decode()
    
    @staticmethod
    def encrypt_field(value: Optional[str]) -> Optional[str]:
        """
        Chiffrer un champ sensible (email, téléphone, etc.)
        Retourne la valeur chiffrée en base64
        """
        if not value:
            return value
        
        try:
            key = SecurityService._get_encryption_key()
            cipher = Fernet(key)
            encrypted = cipher.encrypt(value.encode())
            return base64.urlsafe_b64encode(encrypted).decode()
        except Exception as e:
            logger.error(f"Erreur lors du chiffrement: {e}")
            return value  # Retourner la valeur originale en cas d'erreur
    
    @staticmethod
    def decrypt_field(encrypted_value: Optional[str]) -> Optional[str]:
        """
        Déchiffrer un champ sensible
        Accepte la valeur en base64 et retourne le texte clair
        """
        if not encrypted_value:
            return encrypted_value
        
        try:
            key = SecurityService._get_encryption_key()
            cipher = Fernet(key)
            decrypted = cipher.decrypt(base64.urlsafe_b64decode(encrypted_value))
            return decrypted.decode()
        except Exception as e:
            logger.error(f"Erreur lors du déchiffrement: {e}")
            return encrypted_value  # Retourner la valeur originale en cas d'erreur
    
    @staticmethod
    def create_access_token(
        data: Dict,
        expires_delta: Optional[timedelta] = None
    ) -> Tuple[str, datetime]:
        """
        Créer un token JWT avec expiration
        Retourne le token et la date d'expiration
        """
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(
                minutes=settings.access_token_expire_minutes
            )
        
        to_encode.update({"exp": expire})
        
        try:
            encoded_jwt = jwt.encode(
                to_encode,
                settings.secret_key,
                algorithm=settings.algorithm
            )
            return encoded_jwt, expire
        except Exception as e:
            logger.error(f"Erreur lors de la création du token: {e}")
            raise
    
    @staticmethod
    def verify_token(token: str) -> Optional[Dict]:
        """Vérifier et décoder un token JWT"""
        try:
            payload = jwt.decode(
                token,
                settings.secret_key,
                algorithms=[settings.algorithm]
            )
            return payload
        except JWTError as e:
            logger.error(f"Erreur lors de la vérification du token: {e}")
            return None
    
    @staticmethod
    def hash_sensitive_data(data: str) -> str:
        """
        Hacher les données sensibles (email, téléphone pour stockage sécurisé)
        Utilisé pour la comparaison sans stocker les données brutes
        """
        return hashlib.sha256(data.encode()).hexdigest()
    
    @staticmethod
    def generate_csrf_token() -> str:
        """Générer un token CSRF pour la protection contre les attaques CSRF"""
        return secrets.token_urlsafe(32)
    
    @staticmethod
    def verify_csrf_token(token_submitted: str, token_stored: str) -> bool:
        """
        Vérifier l'authenticité d'un token CSRF
        Utilise une comparaison constant-time pour éviter les attaques temporelles
        """
        return hmac.compare_digest(token_submitted, token_stored)
    
    @staticmethod
    def encrypt_sensitive_field(data: str, salt: Optional[str] = None) -> Tuple[str, str]:
        """
        Crypter un champ sensible avec un salt aléatoire
        Retourne (données_cryptées, salt) pour stockage
        """
        if not salt:
            salt = secrets.token_hex(16)
        
        encrypted = hashlib.pbkdf2_hmac(
            'sha256',
            data.encode(),
            salt.encode(),
            100000  # Itérations
        )
        return encrypted.hex(), salt
    
    @staticmethod
    def decrypt_sensitive_field(encrypted_data: str, salt: str, original_data: str) -> bool:
        """Vérifier les données sensibles cryptées (pas vraiment du décryptage, plutôt une vérification)"""
        encrypted, _ = SecurityService.encrypt_sensitive_field(original_data, salt)
        return hmac.compare_digest(encrypted, encrypted_data)


class PasswordValidator:
    """Validateur avancé de mots de passe"""
    
    MIN_LENGTH = 12
    REQUIRE_UPPERCASE = True
    REQUIRE_LOWERCASE = True
    REQUIRE_DIGITS = True
    REQUIRE_SPECIAL = True
    
    SPECIAL_CHARS = "!@#$%^&*()_+-=[]{}|;:,.<>?"
    
    @classmethod
    def validate(cls, password: str) -> Tuple[bool, str]:
        """
        Valider un mot de passe avec les critères de sécurité
        Retourne (est_valide, message_d_erreur)
        """
        if not password:
            return False, "Le mot de passe est requis"
        
        if len(password) < cls.MIN_LENGTH:
            return False, f"Le mot de passe doit contenir au minimum {cls.MIN_LENGTH} caractères"
        
        if cls.REQUIRE_UPPERCASE and not any(c.isupper() for c in password):
            return False, "Le mot de passe doit contenir au moins une majuscule"
        
        if cls.REQUIRE_LOWERCASE and not any(c.islower() for c in password):
            return False, "Le mot de passe doit contenir au moins une minuscule"
        
        if cls.REQUIRE_DIGITS and not any(c.isdigit() for c in password):
            return False, "Le mot de passe doit contenir au moins un chiffre"
        
        if cls.REQUIRE_SPECIAL and not any(c in cls.SPECIAL_CHARS for c in password):
            return False, f"Le mot de passe doit contenir au moins un caractère spécial: {cls.SPECIAL_CHARS}"
        
        return True, ""


class SQLInjectionProtection:
    """Protection contre les injections SQL"""
    
    DANGEROUS_PATTERNS = [
        "SELECT", "INSERT", "UPDATE", "DELETE", "DROP", "UNION",
        "EXEC", "EXECUTE", "SCRIPT", "JAVASCRIPT", "ALERT",
        "--", "/*", "*/", ";", "OR 1=1", "AND 1=1"
    ]
    
    @staticmethod
    def sanitize_input(user_input: str) -> str:
        """
        Nettoyer l'entrée utilisateur contre les injections SQL
        Note: L'utilisation de requêtes paramétrées (SQLAlchemy) est le meilleur remède
        """
        if not isinstance(user_input, str):
            return str(user_input)
        
        # Convertir en minuscules pour la vérification
        input_upper = user_input.upper()
        
        for pattern in SQLInjectionProtection.DANGEROUS_PATTERNS:
            if pattern in input_upper:
                logger.warning(f"Tentative d'injection SQL détectée: {pattern} dans {user_input}")
                raise ValueError("Entrée invalide détectée")
        
        return user_input
    
    @staticmethod
    def is_safe_input(user_input: str) -> bool:
        """Vérifier si une entrée est sûre sans lever d'exception"""
        try:
            SQLInjectionProtection.sanitize_input(user_input)
            return True
        except ValueError:
            return False


class RateLimiter:
    """Limiteur de débit pour prévenir les attaques par force brute"""
    
    _cache: Dict[str, list] = {}
    
    @staticmethod
    def is_rate_limited(
        key: str,
        max_attempts: int = 5,
        time_window_seconds: int = 300
    ) -> bool:
        """
        Vérifier si une clé a dépassé le limite de débit
        key: identifiant unique (IP, user_id, email, etc.)
        max_attempts: nombre d'essais autorisés dans la fenêtre de temps
        time_window_seconds: fenêtre de temps en secondes
        """
        now = datetime.now(timezone.utc)
        window_start = now - timedelta(seconds=time_window_seconds)
        
        if key not in RateLimiter._cache:
            RateLimiter._cache[key] = []
        
        # Nettoyer les tentatives expirees
        RateLimiter._cache[key] = [
            ts for ts in RateLimiter._cache[key]
            if ts > window_start
        ]
        
        # Vérifier si dépassé
        if len(RateLimiter._cache[key]) >= max_attempts:
            return True
        
        # Enregistrer cette tentative
        RateLimiter._cache[key].append(now)
        return False
    
    @staticmethod
    def reset(key: str):
        """Réinitialiser le compteur pour une clé"""
        if key in RateLimiter._cache:
            RateLimiter._cache[key] = []


# Instance globale du service de sécurité
security_service = SecurityService()
