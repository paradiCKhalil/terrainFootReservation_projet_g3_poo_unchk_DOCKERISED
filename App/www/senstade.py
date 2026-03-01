"""
Gestion des retours clients et des rôles d'administration
Plateforme de réservation de terrain de foot
"""
from fastapi import FastAPI, Depends, HTTPException, Request, Response, Cookie
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime, timedelta, timezone
import logging
import os
from pathlib import Path

# Imports internes
from App.www.config import settings
from App.www.database import init_db, get_db
from App.includes.models import User, UserRole
from App.services.auth import AuthService
from App.services.security import SecurityService, RateLimiter
from App.www.routes import router as api_router
from App.www.admin_routes import admin_router
from App.www.feedback_team_routes import feedback_router, team_router

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Créer l'application FastAPI
app = FastAPI(
    title=settings.app_name,
    description="Plateforme de réservation de terrain de foot",
    version="1.0.0"
)

# Configuration CORS
cors_origins = settings.cors_origins
if isinstance(cors_origins, str):
    cors_origins = eval(cors_origins)

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Montage des fichiers statiques
try:
    static_path = Path(__file__).parent.parent / "front" / "assets"
    if static_path.exists():
        app.mount("/assets", StaticFiles(directory=str(static_path)), name="assets")
        logger.info(f"✅ Fichiers statiques montés: {static_path}")
except Exception as e:
    logger.warning(f"⚠️  Impossible de monter les fichiers statiques: {e}")

# Inclure les routeurs
app.include_router(api_router, prefix="/api/v1", tags=["API"])
app.include_router(admin_router, prefix="/api/v1/admin", tags=["Admin"])
app.include_router(feedback_router, prefix="/api/v1/feedbacks", tags=["Feedback"])
app.include_router(team_router, prefix="/api/v1/teams", tags=["Teams"])

# === ÉVÉNEMENTS LIFECYCLE ===

@app.on_event("startup")
async def startup_event():
    """Exécuté au démarrage de l'application"""
    logger.info("🚀 Démarrage de l'application SenStade...")
    try:
        init_db()
        logger.info("✅ Base de données initialisée")
    except Exception as e:
        logger.error(f"❌ Erreur lors de l'initialisation de la BD: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    """Exécuté à l'arrêt de l'application"""
    logger.info("👋 Arrêt de l'application SenStade")

# === ROUTES DE SANTÉ ===

@app.get("/health")
async def health():
    """Endpoint de vérification simple"""
    return {"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()}

@app.get("/api/v1/health")
async def health_detailed(db: Session = Depends(get_db)):
    """Endpoint de vérification détaillée avec accès BD"""
    try:
        # Tester la connexion BD
        db.execute(text("SELECT 1"))
        db_status = "healthy"
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"
    
    return {
        "status": "ok",
        "database": db_status,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

# === ROUTE RACINE ===

@app.get("/", response_class=HTMLResponse)
async def root():
    """Page d'accueil - Serve index.html"""
    try:
        index_path = Path(__file__).parent.parent / "front" / "index.html"
        if index_path.exists():
            with open(index_path, 'r', encoding='utf-8') as f:
                return f.read()
        else:
            logger.warning(f"index.html non trouvé à {index_path}")
            return "<html><body><h1>SenStade</h1><p>Interface de démarrage</p></body></html>"
    except Exception as e:
        logger.error(f"Erreur lors de la lecture d'index.html: {e}")
        return "<html><body><h1>Erreur</h1><p>Impossible de charger la page d'accueil</p></body></html>"

# === GESTION DES ERREURS ===

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Gestionnaire personnalisé pour les exceptions HTTP"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Gestionnaire personnalisé pour les exceptions générales"""
    logger.error(f"Erreur non gérée: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Erreur interne du serveur",
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    )

# === POINT D'ENTRÉE PRINCIPAL ===

if __name__ == "__main__":
    import uvicorn
    
    # Générer les credentials sécurisés si nécessaire
    from App.www.credentials_generator import SecureCredentialsGenerator
    env_path = Path(__file__).parent.parent.parent / ".env"
    
    if not env_path.exists():
        logger.info("Génération des credentials sécurisés...")
        SecureCredentialsGenerator.generate_env_file_safe(str(env_path))
    
    # Démarrer le serveur
    logger.info(f"🚀 Démarrage du serveur sur {settings.host}:{settings.port}")
    uvicorn.run(
        "App.www.senstade:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info"
    )
