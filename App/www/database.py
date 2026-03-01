"""
Configuration de la Base de Données - SQLAlchemy
Gestion des connexions et session
"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from contextlib import contextmanager
from .config import settings
import logging

logger = logging.getLogger(__name__)

# Configuration du moteur de base de données
engine = create_engine(
    settings.database_url,
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20,
    echo=settings.debug
)

# Session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False
)

# Base pour les modèles ORM
Base = declarative_base()


def get_db() -> Session:
    """
    Dependency pour obtenir une session de base de données
    Usage: @app.get("/items/")
           def read_items(db: Session = Depends(get_db)):
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def get_db_context():
    """Context manager pour les sessions de base de données"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialiser les tables de la base de données"""
    Base.metadata.create_all(bind=engine)
    logger.info("Tables de base de données créées/vérifiées")


def drop_db():
    """Supprimer toutes les tables (ATTENTION: Utilisé en développement uniquement)"""
    Base.metadata.drop_all(bind=engine)
    logger.warning("Toutes les tables ont été supprimées")
