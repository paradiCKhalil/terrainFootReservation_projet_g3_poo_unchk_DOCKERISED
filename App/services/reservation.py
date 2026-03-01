"""
Service de Réservation de Terrain
Gestion complète des réservations de terrain
"""
from sqlalchemy.orm import Session, joinedload
from datetime import datetime, timezone, timedelta
from typing import Optional, List, Tuple
from App.includes.models import Terrain, TerrainReservation, Paiement, User
from decimal import Decimal
import logging

logger = logging.getLogger(__name__)


class TerrainService:
    """Service pour la gestion des terrains"""
    
    @staticmethod
    def get_all_terrains(db: Session) -> List[Terrain]:
        """Récupérer tous les terrains actifs"""
        return db.query(Terrain).filter(Terrain.is_active == True).all()
    
    @staticmethod
    def get_terrain(db: Session, terrain_id: int) -> Optional[Terrain]:
        """Récupérer un terrain spécifique"""
        return db.query(Terrain).filter(Terrain.id == terrain_id).first()
    
    @staticmethod
    def create_terrain(
        db: Session,
        nom: str,
        capacite: int,
        prix_par_heure: float,
        description: str = "",
        localisation: str = "",
        type_surface: str = "synthetique",
        image_url: str = ""
    ) -> Tuple[bool, str, Optional[Terrain]]:
        """Créer un nouveau terrain"""
        
        try:
            # Vérifier que le terrain n'existe pas déjà
            existing = db.query(Terrain).filter(Terrain.nom == nom).first()
            if existing:
                return False, "Ce terrain existe déjà", None
            
            # Créer le terrain
            new_terrain = Terrain(
                nom=nom,
                capacite=capacite,
                prix_par_heure=Decimal(str(prix_par_heure)),
                description=description,
                localisation=localisation,
                type_surface=type_surface,
                image_url=image_url,
                is_active=True
            )
            
            db.add(new_terrain)
            db.commit()
            db.refresh(new_terrain)
            
            logger.info(f"Nouveau terrain créé: {nom}")
            return True, "Terrain créé avec succès", new_terrain
            
        except Exception as e:
            db.rollback()
            logger.error(f"Erreur lors de la création du terrain: {e}")
            return False, "Erreur lors de la création du terrain", None


class ReservationService:
    """Service pour la gestion des réservations de terrain"""
    
    @staticmethod
    def check_terrain_disponible(
        db: Session,
        terrain_id: int,
        date_debut: datetime,
        date_fin: datetime
    ) -> Tuple[bool, str, Optional[TerrainReservation]]:
        """
        Vérifier si un terrain est disponible pour les dates/heures demandées
        Retourne (disponible, message, conflicting_reservation)
        """
        
        try:
            terrain = db.query(Terrain).filter(Terrain.id == terrain_id).first()
            if not terrain:
                return False, "Terrain non trouvé", None
            
            if not terrain.is_active:
                return False, "Ce terrain n'est pas disponible", None
            
            # Vérifier les réservations existantes qui se chevauchent (y compris payees)
            conflicting = db.query(TerrainReservation).filter(
                TerrainReservation.terrain_id == terrain_id,
                TerrainReservation.statut.in_(["en_attente", "confirmee", "payee"]),
                TerrainReservation.date_debut < date_fin,
                TerrainReservation.date_fin > date_debut
            ).first()
            
            if conflicting:
                return False, "Ce terrain est déjà réservé pour cette période", conflicting
            
            return True, "", None
            
        except Exception as e:
            logger.error(f"Erreur lors de la vérification de disponibilité: {e}")
            return False, "Erreur lors de la vérification de disponibilité", None
    
    @staticmethod
    def create_reservation(
        db: Session,
        user_id: int,
        terrain_id: int,
        date_debut: datetime,
        date_fin: datetime,
        nombre_personnes: int = 1,
        notes: str = ""
    ) -> Tuple[bool, str, Optional[TerrainReservation]]:
        """
        Créer une nouvelle réservation de terrain
        Tarification: par quart d'heure (15 minutes)
        Retourne (succès, message, réservation)
        """
        
        try:
            import math
            
            # Vérifier la disponibilité
            disponible, message, conflicting = ReservationService.check_terrain_disponible(
                db, terrain_id, date_debut, date_fin
            )
            
            if not disponible:
                return False, message, None
            
            # Récupérer le terrain et l'utilisateur
            terrain = db.query(Terrain).filter(Terrain.id == terrain_id).first()
            user = db.query(User).filter(User.id == user_id).first()
            
            if not user:
                return False, "Utilisateur non trouvé", None
            
            # Calculer le prix total par quart d'heure (15 minutes)
            hours = (date_fin - date_debut).total_seconds() / 3600
            
            # Nombre de quarts d'heure (arrondir vers le haut)
            quarter_hours = math.ceil(hours * 4)
            
            # Prix par quart d'heure = prix_par_heure / 4
            price_per_quarter_hour = Decimal(str(terrain.prix_par_heure)) / Decimal('4')
            
            # Prix total
            prix_total = price_per_quarter_hour * Decimal(str(quarter_hours))
            
            # Créer la réservation
            reservation = TerrainReservation(
                user_id=user_id,
                terrain_id=terrain_id,
                date_debut=date_debut,
                date_fin=date_fin,
                nombre_personnes=nombre_personnes,
                prix_total=prix_total,
                statut="en_attente",
                notes=notes
            )
            
            db.add(reservation)
            db.commit()
            db.refresh(reservation)
            
            logger.info(f"Réservation créée: {reservation.id}")
            return True, "Réservation créée avec succès", reservation
            
        except Exception as e:
            db.rollback()
            logger.error(f"Erreur lors de la création de la réservation: {e}")
            return False, "Erreur lors de la création de la réservation", None
    
    @staticmethod
    def confirm_reservation(
        db: Session,
        reservation_id: int
    ) -> Tuple[bool, str]:
        """Confirmer une réservation"""
        
        try:
            reservation = db.query(TerrainReservation).filter(
                TerrainReservation.id == reservation_id
            ).first()
            
            if not reservation:
                return False, "Réservation non trouvée"
            
            if reservation.statut != "en_attente":
                return False, f"Cette réservation ne peut pas être confirmée (statut: {reservation.statut})"
            
            reservation.statut = "confirmee"
            reservation.updated_at = datetime.now(timezone.utc)
            db.commit()
            
            logger.info(f"Réservation confirmée: {reservation_id}")
            return True, "Réservation confirmée"
            
        except Exception as e:
            db.rollback()
            logger.error(f"Erreur lors de la confirmation: {e}")
            return False, "Erreur lors de la confirmation"
    
    @staticmethod
    def cancel_reservation(
        db: Session,
        reservation_id: int,
        reason: str = ""
    ) -> Tuple[bool, str]:
        """Annuler une réservation"""
        
        try:
            reservation = db.query(TerrainReservation).filter(
                TerrainReservation.id == reservation_id
            ).first()
            
            if not reservation:
                return False, "Réservation non trouvée"
            
            if reservation.statut == "annulee":
                return False, "Cette réservation est déjà annulée"
            
            # Si on annule une réservation "payee" ou "confirmee", 
            # restaurer les réservations "non_payee" au même créneau
            if reservation.statut in ["payee", "confirmee"]:
                # Chercher une réservation "non_payee" avec les mêmes paramètres
                previous_reservation = db.query(TerrainReservation).filter(
                    TerrainReservation.terrain_id == reservation.terrain_id,
                    TerrainReservation.date_debut == reservation.date_debut,
                    TerrainReservation.date_fin == reservation.date_fin,
                    TerrainReservation.statut == "non_payee",
                    TerrainReservation.id != reservation_id
                ).first()
                
                if previous_reservation:
                    logger.info(f"Restauration réservation {previous_reservation.id} de 'non_payee' à 'en_attente'")
                    previous_reservation.statut = "en_attente"
            
            # Mettre à jour la réservation à annuler
            reservation.statut = "annulee"
            reservation.updated_at = datetime.now(timezone.utc)
            if reason:
                reservation.notes = f"Annulation: {reason}\n{reservation.notes}"
            
            # Faire un seul commit pour les deux modifications
            db.commit()
            
            logger.info(f"Réservation annulée: {reservation_id}")
            return True, "Réservation annulée"
            
        except Exception as e:
            db.rollback()
            logger.error(f"Erreur lors de l'annulation: {e}")
            return False, "Erreur lors de l'annulation"
    
    @staticmethod
    def get_user_reservations(
        db: Session,
        user_id: int,
        statut: Optional[str] = None
    ) -> List[TerrainReservation]:
        """Récupérer les réservations d'un utilisateur"""
        
        query = db.query(TerrainReservation).options(
            joinedload(TerrainReservation.user),
            joinedload(TerrainReservation.terrain)
        ).filter(
            TerrainReservation.user_id == user_id
        )
        
        if statut:
            query = query.filter(TerrainReservation.statut == statut)
        
        return query.order_by(TerrainReservation.date_debut.desc()).all()
    
    @staticmethod
    def get_reservations_for_period(
        db: Session,
        terrain_id: int,
        date_debut: datetime,
        date_fin: datetime
    ) -> List[TerrainReservation]:
        """Obtenir toutes les réservations d'un terrain pour une période"""
        
        return db.query(TerrainReservation).filter(
            TerrainReservation.terrain_id == terrain_id,
            TerrainReservation.date_debut < date_fin,
            TerrainReservation.date_fin > date_debut,
            TerrainReservation.statut.in_(["en_attente", "confirmee"])
        ).all()


# Instance globale
terrain_service = TerrainService()
reservation_service = ReservationService()
