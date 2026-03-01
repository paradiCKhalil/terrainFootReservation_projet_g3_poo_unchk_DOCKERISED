"""
Service de Paiement et Billetterie
Gestion des paiements, des billets et des QR codes
"""
from sqlalchemy.orm import Session, joinedload
from datetime import datetime, timezone
from typing import Optional, Tuple, List
from decimal import Decimal
from App.includes.models import (
    Paiement, Billet, Billeterie, Match, TerrainReservation,
    User
)
import qrcode
import io
import base64
import secrets
import logging

logger = logging.getLogger(__name__)


class PaymentService:
    """Service pour la gestion des paiements"""
    
    METHODES_VALIDES = ["wave", "orange_money", "carte"]
    
    @staticmethod
    def create_payment(
        db: Session,
        user_id: int,
        montant: float,
        methode: str,
        reservation_id: Optional[int] = None,
        billet_id: Optional[int] = None
    ) -> Tuple[bool, str, Optional[Paiement]]:
        """
        Créer un paiement
        Retourne (succès, message, paiement)
        """
        
        try:
            # Valider la méthode
            if methode not in PaymentService.METHODES_VALIDES:
                return False, f"Méthode de paiement invalide. Valides: {PaymentService.METHODES_VALIDES}", None
            
            # Générer une référence de transaction unique
            reference_transaction = f"TX-{secrets.token_hex(8).upper()}"
            
            # Vérifier que au moins une cible est spécifiée
            if not reservation_id and not billet_id:
                return False, "Une réservation ou un billet doit être spécifié", None
            
            # Créer le paiement
            payment = Paiement(
                user_id=user_id,
                reference_transaction=reference_transaction,
                montant=Decimal(str(montant)),
                methode=methode,
                devise="XOF",  # Franc CFA
                statut="complete",  # Paiement confirmé
                reservation_id=reservation_id,
                billet_id=billet_id,
                date_confirmation=datetime.now(timezone.utc)
            )
            
            db.add(payment)
            db.commit()
            db.refresh(payment)
            
            logger.info(f"Paiement créé: {reference_transaction}", extra={
                "user_id": user_id,
                "montant": montant,
                "methode": methode
            })
            
            return True, f"Paiement créé avec référence: {reference_transaction}", payment
            
        except Exception as e:
            db.rollback()
            logger.error(f"Erreur lors de la création du paiement: {e}")
            return False, "Erreur lors de la création du paiement", None
    
    @staticmethod
    def confirm_payment(
        db: Session,
        payment_id: int,
        date_confirmation: Optional[datetime] = None
    ) -> Tuple[bool, str]:
        """Confirmer un paiement"""
        
        try:
            payment = db.query(Paiement).filter(Paiement.id == payment_id).first()
            
            if not payment:
                return False, "Paiement non trouvé"
            
            if payment.statut != "en_attente":
                return False, f"Ce paiement ne peut pas être confirmé (statut: {payment.statut})"
            
            # Mettre à jour le paiement
            payment.statut = "complete"
            payment.date_confirmation = date_confirmation or datetime.now(timezone.utc)
            payment.updated_at = datetime.now(timezone.utc)
            
            # Si une réservation est liée, la confirmer
            if payment.reservation_id:
                reservation = db.query(TerrainReservation).filter(
                    TerrainReservation.id == payment.reservation_id
                ).first()
                if reservation and reservation.statut == "en_attente":
                    reservation.statut = "confirmee"
                    reservation.updated_at = datetime.now(timezone.utc)
            
            # Si un billet est lié, le marquer comme valide
            if payment.billet_id:
                billet = db.query(Billet).filter(
                    Billet.id == payment.billet_id
                ).first()
                if billet and billet.statut == "en_attente":
                    billet.statut = "valide"
                    billet.updated_at = datetime.now(timezone.utc)
            
            db.commit()
            
            logger.info(f"Paiement confirmé: {payment.reference_transaction}")
            return True, "Paiement confirmé"
            
        except Exception as e:
            db.rollback()
            logger.error(f"Erreur lors de la confirmation du paiement: {e}")
            return False, "Erreur lors de la confirmation du paiement"
    
    @staticmethod
    def refund_payment(
        db: Session,
        payment_id: int,
        reason: str = ""
    ) -> Tuple[bool, str]:
        """Rembourser un paiement"""
        
        try:
            payment = db.query(Paiement).filter(Paiement.id == payment_id).first()
            
            if not payment:
                return False, "Paiement non trouvé"
            
            if payment.statut not in ["complete", "en_attente"]:
                return False, f"Ce paiement ne peut pas être remboursé (statut: {payment.statut})"
            
            payment.statut = "remboursee"
            payment.updated_at = datetime.now(timezone.utc)
            db.commit()
            
            logger.info(f"Paiement remboursé: {payment.reference_transaction}", extra={
                "reason": reason
            })
            
            return True, "Paiement remboursé"
            
        except Exception as e:
            db.rollback()
            logger.error(f"Erreur lors du remboursement: {e}")
            return False, "Erreur lors du remboursement"
    
    @staticmethod
    def get_user_payments(
        db: Session,
        user_id: int,
        statut: str = None
    ) -> List[Paiement]:
        """Récupérer les paiements d'un utilisateur"""
        
        try:
            query = db.query(Paiement).filter(Paiement.user_id == user_id)
            
            if statut:
                query = query.filter(Paiement.statut == statut)
            
            # Charger les relations
            query = query.options(
                joinedload(Paiement.user),
                joinedload(Paiement.reservation),
                joinedload(Paiement.billet)
            )
            
            payments = query.order_by(Paiement.date_transaction.desc()).all()
            return payments
            
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des paiements: {e}")
            return []


class TicketService:
    """Service pour la gestion des billets et QR codes"""
    
    @staticmethod
    def generate_qr_code(data: str) -> str:
        """
        Générer un QR code et le retourner en base64
        Data: données à encoder dans le QR code
        """
        try:
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(data)
            qr.make(fit=True)
            
            # Créer une image
            img = qr.make_image(fill_color="black", back_color="white")
            
            # Convertir en base64
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            buffer.seek(0)
            img_base64 = base64.b64encode(buffer.getvalue()).decode()
            
            return f"data:image/png;base64,{img_base64}"
            
        except Exception as e:
            logger.error(f"Erreur lors de la génération du QR code: {e}")
            return ""
    
    @staticmethod
    def create_ticket(
        db: Session,
        user_id: int,
        billeterie_id: int,
        prix: float
    ) -> Tuple[bool, str, Optional[Billet]]:
        """
        Créer un billet avec QR code
        Retourne (succès, message, billet)
        """
        
        try:
            # Vérifier que la billeterie existe et a des places disponibles
            billeterie = db.query(Billeterie).filter(
                Billeterie.id == billeterie_id
            ).first()
            
            if not billeterie:
                return False, "Billeterie non trouvée", None
            
            if billeterie.quota_disponible <= 0:
                return False, "Plus de places disponibles", None
            
            # Générer un numéro de billet unique
            numero_billet = f"BL-{secrets.token_hex(6).upper()}"
            
            # Générer les données du QR code
            qr_data = f"{numero_billet}|{user_id}|{billeterie_id}|{datetime.now(timezone.utc).isoformat()}"
            qr_code_value = TicketService.generate_qr_code(qr_data)
            
            # Créer le billet
            billet = Billet(
                user_id=user_id,
                billeterie_id=billeterie_id,
                numero_billet=numero_billet,
                qr_code=qr_code_value,
                prix=Decimal(str(prix)),
                statut="valide",  # En attente de paiement
                date_achat=datetime.now(timezone.utc)
            )
            
            db.add(billet)
            
            # Décrémenter le quota disponible
            billeterie.quota_disponible -= 1
            
            db.commit()
            db.refresh(billet)
            
            logger.info(f"Billet créé: {numero_billet}")
            return True, "Billet créé avec succès", billet
            
        except Exception as e:
            db.rollback()
            logger.error(f"Erreur lors de la création du billet: {e}")
            return False, "Erreur lors de la création du billet", None
    
    @staticmethod
    def validate_ticket(
        db: Session,
        numero_billet: str
    ) -> Tuple[bool, str, Optional[Billet]]:
        """
        Valider un billet à l'entrée
        Retourne (succès, message, billet)
        """
        
        try:
            billet = db.query(Billet).filter(
                Billet.numero_billet == numero_billet
            ).first()
            
            if not billet:
                return False, "Billet non trouvé", None
            
            if billet.statut == "utilise":
                return False, "Ce billet a déjà été utilisé", billet
            
            if billet.statut == "annule":
                return False, "Ce billet a été annulé", billet
            
            if billet.statut == "expire":
                return False, "Ce billet est expiré", billet
            
            # Marquer le billet comme utilisé
            billet.statut = "utilise"
            billet.date_utilisation = datetime.now(timezone.utc)
            billet.updated_at = datetime.now(timezone.utc)
            
            db.commit()
            
            logger.info(f"Billet validé: {numero_billet}")
            return True, "Billet validé avec succès", billet
            
        except Exception as e:
            db.rollback()
            logger.error(f"Erreur lors de la validation du billet: {e}")
            return False, "Erreur lors de la validation du billet", None
    
    @staticmethod
    def get_user_tickets(
        db: Session,
        user_id: int,
        statut: Optional[str] = None
    ) -> List[Billet]:
        """Obtenir les billets d'un utilisateur"""
        
        from App.includes.models import Billeterie
        
        query = db.query(Billet).options(
            joinedload(Billet.user),
            joinedload(Billet.billeterie).joinedload(Billeterie.match)
        ).filter(Billet.user_id == user_id)
        
        if statut:
            query = query.filter(Billet.statut == statut)
        
        return query.order_by(Billet.date_achat.desc()).all()


# Instances globales
payment_service = PaymentService()
ticket_service = TicketService()
