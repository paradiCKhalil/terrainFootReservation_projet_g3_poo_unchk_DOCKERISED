"""
Service de Gestion des Feedbacks
"""
from sqlalchemy.orm import Session, joinedload
from datetime import datetime, timezone
from typing import Optional, List, Tuple, Any
from App.includes.models import Feedback, User
import logging

logger = logging.getLogger(__name__)


class FeedbackService:
    """Service pour la gestion des feedbacks"""
    
    @staticmethod
    def get_all_feedbacks(db: Session, statut: str = None, categorie: str = None) -> List:
        """Récupérer tous les feedbacks"""
        try:
            query = db.query(Feedback).options(
                joinedload(Feedback.user)
            )
            
            if statut:
                query = query.filter(Feedback.statut == statut)
            
            if categorie:
                query = query.filter(Feedback.categorie == categorie)
            
            return query.all()
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des feedbacks: {e}")
            return []
    
    @staticmethod
    def get_user_feedbacks(db: Session, user_id: int) -> List:
        """Récupérer les feedbacks d'un utilisateur"""
        try:
            feedbacks = db.query(Feedback).filter(
                Feedback.user_id == user_id
            ).order_by(Feedback.created_at.desc()).all()
            return feedbacks
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des feedbacks utilisateur: {e}")
            return []
    
    @staticmethod

    def mark_feedback_as_read(db: Session, feedback_id: int) -> Tuple[bool, str]:
        """Marquer un feedback comme lu"""
        try:
            feedback = db.query(Feedback).filter(Feedback.id == feedback_id).first()
            if not feedback:
                return False, "Feedback non trouvé"
            
            feedback.statut = "lue"
            db.commit()
            return True, "Feedback marqué comme lu"
        except Exception as e:
            logger.error(f"Erreur lors du marquage du feedback: {e}")
            return False, str(e)
    
    @staticmethod
    def reply_feedback(db: Session, feedback_id: int, reponse: str) -> Tuple[bool, str]:
        """Répondre à un feedback"""
        try:
            feedback = db.query(Feedback).filter(Feedback.id == feedback_id).first()
            if not feedback:
                return False, "Feedback non trouvé"
            
            feedback.reponse = reponse
            feedback.statut = "repondu"
            db.commit()
            return True, "Réponse envoyée"
        except Exception as e:
            logger.error(f"Erreur lors de la réponse au feedback: {e}")
            return False, str(e)
    
    @staticmethod
    def create_feedback(
        db: Session,
        user_id: int,
        titre: str,
        contenu: str,
        note: int = 5,
        categorie: str = "general"
    ) -> Tuple[bool, str, Optional[Any]]:
        """Créer un nouveau feedback"""
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return False, "Utilisateur non trouvé", None
            
            feedback = Feedback(
                user_id=user_id,
                titre=titre,
                contenu=contenu,
                note=note,
                categorie=categorie,
                statut="non_lu"
            )
            db.add(feedback)
            db.commit()
            
            return True, "Feedback créé avec succès", feedback
        except Exception as e:
            logger.error(f"Erreur lors de la création du feedback: {e}")
            return False, str(e), None


# Instance globale
feedback_service = FeedbackService()
