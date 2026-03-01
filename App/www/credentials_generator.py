"""
Générateur sécurisé de credentials
Génère les secrets de manière cryptographiquement sécurisée
Lance au démarrage ou dans un script de setup
"""
import os
import secrets
import string
from pathlib import Path
from typing import Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SecureCredentialsGenerator:
    """Générateur sécurisé et non reproductible de credentials"""
    
    MIN_LENGTH = 52
    ALPHABET_STRONG = string.ascii_letters + string.digits + "!@#$%^&*()_+-=[]{}|;:,.<>?"
    
    @staticmethod
    def generate_random_secret(length: int = MIN_LENGTH) -> str:
        """
        Générer un secret aléatoire cryptographiquement sécurisé
        - Longueur minimale: 52 caractères
        - Entropie maximale
        - Non reproductible
        """
        if length < SecureCredentialsGenerator.MIN_LENGTH:
            length = SecureCredentialsGenerator.MIN_LENGTH
        
        # Utiliser secrets pour l'entropie maximale
        return ''.join(
            secrets.choice(SecureCredentialsGenerator.ALPHABET_STRONG)
            for _ in range(length)
        )
    
    @staticmethod
    def generate_credentials() -> Tuple[str, str, str, str]:
        """
        Générer tous les credentials sécurisés
        Retourne (DB_PASSWORD, SECRET_KEY, DB_USER, DB_NAME)
        """
        
        # Générer une base sécurisée pour les usernames (éviter les caractères spéciaux en BD)
        db_user = "senstade_" + secrets.token_hex(8)
        db_name = "senstade_" + secrets.token_hex(8)
        
        # Générer les secrets complexes (avec caractères spéciaux)
        db_password = SecureCredentialsGenerator.generate_random_secret(52)
        secret_key = SecureCredentialsGenerator.generate_random_secret(64)
        
        return db_password, secret_key, db_user, db_name
    
    @staticmethod
    def update_env_file(env_path: str) -> bool:
        """
        Mettre à jour le fichier .env avec les nouveaux credentials
        Crée le fichier s'il n'existe pas, met à jour les valeurs auto_generated
        """
        try:
            db_password, secret_key, db_user, db_name = SecureCredentialsGenerator.generate_credentials()
            
            # Lire le fichier existant ou créer un nouveau
            env_lines = []
            if os.path.exists(env_path):
                with open(env_path, 'r') as f:
                    env_lines = f.readlines()
            
            # Mise à jour des valeurs
            new_env = {}
            for line in env_lines:
                if line.startswith("DB_PASSWORD=") or line.startswith("# DB_PASSWORD="):
                    new_env['DB_PASSWORD'] = False
                elif line.startswith("SECRET_KEY=") or line.startswith("# SECRET_KEY="):
                    new_env['SECRET_KEY'] = False
                elif line.startswith("DB_USER="):
                    new_env['DB_USER'] = False
                elif line.startswith("DB_NAME="):
                    new_env['DB_NAME'] = False
            
            # Créer le contenu du nouveau fichier
            new_content = ""
            for line in env_lines:
                if line.startswith("DB_PASSWORD="):
                    new_content += f"DB_PASSWORD={db_password}\n"
                    new_env['DB_PASSWORD'] = True
                elif line.startswith("SECRET_KEY="):
                    new_content += f"SECRET_KEY={secret_key}\n"
                    new_env['SECRET_KEY'] = True
                elif line.startswith("DB_USER="):
                    new_content += f"DB_USER={db_user}\n"
                    new_env['DB_USER'] = True
                elif line.startswith("DB_NAME="):
                    new_content += f"DB_NAME={db_name}\n"
                    new_env['DB_NAME'] = True
                else:
                    new_content += line
            
            # Ajouter les variables manquantes
            if not new_env.get('DB_PASSWORD'):
                new_content += f"\nDB_PASSWORD={db_password}\n"
            if not new_env.get('SECRET_KEY'):
                new_content += f"SECRET_KEY={secret_key}\n"
            if not new_env.get('DB_USER'):
                new_content += f"DB_USER={db_user}\n"
            if not new_env.get('DB_NAME'):
                new_content += f"DB_NAME={db_name}\n"
            
            # Écrire le fichier avec permissions restrictives
            with open(env_path, 'w') as f:
                f.write(new_content)
            
            # Définir les permissions du fichier à 600 (lire/écrire pour l'owner uniquement)
            os.chmod(env_path, 0o600)
            
            logger.info("✅ Fichier .env mis à jour avec credentials sécurisés")
            logger.info(f"📁 Permissions du fichier: 0o600 (propriétaire uniquement)")
            logger.info(f"🔐 DB_USER: {db_user}")
            logger.info(f"🔐 DB_NAME: {db_name}")
            logger.info("⚠️  Ne JAMAIS commiter le fichier .env dans git")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la mise à jour du fichier .env: {e}")
            return False
    
    @staticmethod
    def generate_env_file_safe(env_path: str) -> bool:
        """
        Générer un fichier .env complet et sécurisé
        Idéal pour la première initialisation
        """
        try:
            db_password, secret_key, db_user, db_name = SecureCredentialsGenerator.generate_credentials()
            
            env_content = f"""# Configuration SenStade - Générée automatiquement
# ⚠️  NE PAS COMMITER DANS GIT - Ajouter .env à .gitignore

# === BASE DE DONNÉES ===
DB_HOST=mysql
DB_PORT=3306
DB_NAME={db_name}
DB_USER={db_user}
DB_PASSWORD={db_password}

# === APPLICATION ===
DEBUG=False
SECRET_KEY={secret_key}
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
SESSION_TIMEOUT_MINUTES=15

# === SÉCURITÉ ===
CORS_ORIGINS=["https://localhost:2026", "https://127.0.0.1:2026"]
ALLOWED_HOSTS=["localhost", "127.0.0.1"]

# === SESSIONS ===
SESSION_COOKIE_SECURE=True
SESSION_COOKIE_HTTPONLY=True
SESSION_COOKIE_SAMESITE=Lax

# === EMAIL (optionnel) ===
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=
SMTP_PASSWORD=

# === PAYEMENTS (optionnel) ===
WAVE_API_KEY=
ORANGE_MONEY_API_KEY=
STRIPE_API_KEY=
"""
            
            # Écrire le fichier
            with open(env_path, 'w') as f:
                f.write(env_content)
            
            # Définir les permissions du fichier à 600 (lire/écrire pour l'owner uniquement)
            os.chmod(env_path, 0o600)
            
            logger.info("✅ Fichier .env créé avec succès")
            logger.info(f"🔐 Credentials générés de manière cryptographiquement sécurisée")
            logger.info(f"📁 Permissions du fichier: 0o600 (propriétaire uniquement)")
            logger.info(f"🔐 DB_USER: {db_user}")
            logger.info(f"🔐 DB_NAME: {db_name}")
            logger.info("⚠️  Ajoutez .env à .gitignore")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la création du fichier .env: {e}")
            return False


def main():
    """Script principal pour générer les credentials"""
    import sys
    
    # Aller au répertoire racine du projet
    root_dir = Path(__file__).parent.parent.parent
    env_path = root_dir / ".env"
    
    logger.info("🔐 Générateur de Credentials Sécurisés - SenStade")
    logger.info("=" * 50)
    
    if env_path.exists():
        # Fichier .env existe, mettre à jour les valeurs auto-générées
        logger.info("Fichier .env détecté. Mise à jour des credentials...")
        SecureCredentialsGenerator.update_env_file(str(env_path))
    else:
        # Créer un nouveau fichier .env
        logger.info("Création d'un nouveau fichier .env...")
        SecureCredentialsGenerator.generate_env_file_safe(str(env_path))
    
    logger.info("=" * 50)
    logger.info("✅ Génération des credentials terminée")


if __name__ == "__main__":
    main()
