"""
Configuration centrale de l'application SenStade
Gestion des paramètres d'environnement et de la sécurité
"""
from pydantic_settings import BaseSettings
from typing import List
import os
from pathlib import Path
from urllib.parse import quote

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Configuration principale de l'application"""
    
    # === BASE DE DONNÉES ===
    db_host: str = "mysql"
    db_port: int = 3306
    db_name: str = "senstade_db"
    db_user: str = "senstade_user"
    db_password: str = ""
    
    @property
    def database_url(self) -> str:
        encoded_password = quote(self.db_password, safe='')
        return f"mysql+pymysql://{self.db_user}:{encoded_password}@{self.db_host}:{self.db_port}/{self.db_name}"
    
    # === APPLICATION ===
    debug: bool = False
    app_name: str = "SenStade - Réservation Terrain de Foot"
    app_version: str = "1.0.0"
    api_prefix: str = "/api/v1"
    
    # === SÉCURITÉ ===
    secret_key: str = ""
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    session_timeout_minutes: int = 15
    logout_timeout_minutes: int = 3
    
    # === CORS ET HOSTS ===
    cors_origins: List[str] = ["https://localhost:2026", "https://127.0.0.1:2026"]
    allowed_hosts: List[str] = ["localhost", "127.0.0.1"]
    
    # === SESSIONS ===
    session_cookie_name: str = "senstade_session"
    session_cookie_secure: bool = True
    session_cookie_httponly: bool = True
    session_cookie_samesite: str = "Lax"
    
    # === EMAIL ===
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from_email: str = "noreply@senstade.sn"
    
    # === PAIEMENTS ===
    wave_api_key: str = ""
    wave_api_url: str = "https://api.wave.com/v1"
    orange_money_api_key: str = ""
    stripe_api_key: str = ""
    
    # === CHEMINS ===
    uploads_dir: str = "App/front/assets/contents/uploads"
    logs_dir: str = "logs"
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"


# Instance globale des paramètres
settings = Settings()
