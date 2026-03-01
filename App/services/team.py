"""
Service de Gestion d'Équipes et Réservations Groupées
Pour les réservations d'équipes et groupes
"""
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from typing import Optional, Tuple, List
from App.includes.models import Equipe, User, TerrainReservation
import logging

logger = logging.getLogger(__name__)


class TeamService:
    """Service pour la gestion des équipes/groupes"""
    
    @staticmethod
    def create_team(
        db: Session,
        user_id: int,
        nom: str,
        description: str = "",
        nombre_membres: int = 11,
        couleur_maillot: str = "",
        logo_url: str = ""
    ) -> Tuple[bool, str, Optional[Equipe]]:
        """
        Créer une équipe/groupe
        Retourne (succès, message, équipe)
        """
        
        try:
            # Valider l'input
            if not nom or len(nom) < 3:
                return False, "Le nom de l'équipe doit contenir au moins 3 caractères", None
            
            if nombre_membres < 11:
                return False, "L'équipe doit avoir au moins 11 membres", None
            
            # Vérifier que l'équipe n'existe pas déjà
            existing = db.query(Equipe).filter(
                Equipe.nom == nom,
                Equipe.createur_id == user_id
            ).first()
            
            if existing:
                return False, "Une équipe avec ce nom existe déjà", None
            
            # Créer l'équipe
            team = Equipe(
                nom=nom,
                description=description,
                createur_id=user_id,
                nombre_membres=nombre_membres,
                couleur_maillot=couleur_maillot,
                logo_url=logo_url
            )
            
            db.add(team)
            db.commit()
            db.refresh(team)
            
            logger.info(f"Équipe créée: {nom} par user {user_id}")
            return True, "Équipe créée avec succès", team
            
        except Exception as e:
            db.rollback()
            logger.error(f"Erreur lors de la création de l'équipe: {e}")
            return False, "Erreur lors de la création de l'équipe", None
    
    @staticmethod
    def get_team(
        db: Session,
        team_id: int
    ) -> Optional[Equipe]:
        """Récupérer une équipe"""
        return db.query(Equipe).filter(Equipe.id == team_id).first()
    
    @staticmethod
    def get_user_teams(
        db: Session,
        user_id: int
    ) -> List[Equipe]:
        """Récupérer toutes les équipes d'un utilisateur"""
        return db.query(Equipe).filter(
            Equipe.createur_id == user_id
        ).order_by(Equipe.created_at.desc()).all()
    
    @staticmethod
    def update_team(
        db: Session,
        team_id: int,
        user_id: int,
        **kwargs
    ) -> Tuple[bool, str]:
        """Mettre à jour une équipe"""
        
        try:
            team = db.query(Equipe).filter(Equipe.id == team_id).first()
            
            if not team:
                return False, "Équipe non trouvée"
            
            # Vérifier l'autorisation (créateur uniquement)
            if team.createur_id != user_id:
                return False, "Vous n'avez pas la permission de modifier cette équipe"
            
            # Mettre à jour les champs autorisés
            allowed_fields = ['nom', 'description', 'nombre_membres', 'couleur_maillot', 'logo_url']
            
            for field, value in kwargs.items():
                if field in allowed_fields and value is not None:
                    setattr(team, field, value)
            
            team.updated_at = datetime.now(timezone.utc)
            db.commit()
            db.refresh(team)
            
            logger.info(f"Équipe mise à jour: {team_id}")
            return True, "Équipe mise à jour avec succès"
            
        except Exception as e:
            db.rollback()
            logger.error(f"Erreur lors de la mise à jour: {e}")
            return False, "Erreur lors de la mise à jour"
    
    @staticmethod
    def delete_team(
        db: Session,
        team_id: int,
        user_id: int
    ) -> Tuple[bool, str]:
        """Supprimer une équipe"""
        
        try:
            team = db.query(Equipe).filter(Equipe.id == team_id).first()
            
            if not team:
                return False, "Équipe non trouvée"
            
            # Vérifier l'autorisation
            if team.createur_id != user_id:
                return False, "Vous n'avez pas la permission de supprimer cette équipe"
            
            db.delete(team)
            db.commit()
            
            logger.info(f"Équipe supprimée: {team_id}")
            return True, "Équipe supprimée avec succès"
            
        except Exception as e:
            db.rollback()
            logger.error(f"Erreur lors de la suppression: {e}")
            return False, "Erreur lors de la suppression"


class GroupReservationService:
    """Service pour les réservations groupées"""
    
    @staticmethod
    def create_group_reservation(
        db: Session,
        team_id: int,
        terrain_id: int,
        date_debut: datetime,
        date_fin: datetime,
        user_id: int,
        notes: str = ""
    ) -> Tuple[bool, str, Optional[TerrainReservation]]:
        """
        Créer une réservation groupée pour une équipe
        Retourne (succès, message, réservation)
        """
        
        try:
            # Vérifier que l'équipe existe et que l'utilisateur l'a créée
            team = db.query(Equipe).filter(Equipe.id == team_id).first()
            
            if not team:
                return False, "Équipe non trouvée", None
            
            if team.createur_id != user_id:
                return False, "Vous n'avez pas la permission sur cette équipe", None
            
            # Importer le service de réservation
            from App.services.reservation import reservation_service
            
            # Ajouter le tag d'équipe aux notes
            notes_updated = f"[ÉQUIPE: {team.nom}] {notes}" if notes else f"[ÉQUIPE: {team.nom}]"
            
            # On crée la réservation comme d'habitude
            success, message, reservation = reservation_service.create_reservation(
                db=db,
                user_id=user_id,
                terrain_id=terrain_id,
                date_debut=date_debut,
                date_fin=date_fin,
                nombre_personnes=team.nombre_membres,
                notes=notes_updated
            )
            
            if success:
                logger.info(f"Réservation groupée créée: équipe {team_id}, réservation {reservation.id}")
            
            return success, message, reservation
            
        except Exception as e:
            logger.error(f"Erreur lors de la réservation groupée: {e}")
            return False, "Erreur lors de la création de la réservation groupée", None
    
    @staticmethod
    def get_team_reservations(
        db: Session,
        team_id: int,
        user_id: int
    ) -> List[TerrainReservation]:
        """Récupérer les réservations d'une équipe"""
        
        # Vérifier que l'équipe appartient à l'utilisateur
        team = db.query(Equipe).filter(Equipe.id == team_id).first()
        
        if not team or team.createur_id != user_id:
            return []
        
        # Récupérer les réservations avec le tag d'équipe
        reservations = db.query(TerrainReservation).filter(
            TerrainReservation.user_id == user_id,
            TerrainReservation.notes.like(f"%[ÉQUIPE: {team.nom}]%")
        ).order_by(TerrainReservation.date_debut.desc()).all()
        
        return reservations


# Instances globales
team_service = TeamService()
group_reservation_service = GroupReservationService()
