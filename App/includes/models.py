"""
Modèles de base de données (Modèles SQLAlchemy)
Définition des tables et relations
"""
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Float, Boolean, 
    ForeignKey, Enum, UniqueConstraint, Index, DECIMAL
)
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from App.www.database import Base


class UserRole(str, enum.Enum):
    """Rôles des utilisateurs"""
    USER = "user"
    ADMIN_FULL = "admin_full"
    ADMIN_BILLETS = "admin_billets"
    ADMIN_TERRAINS = "admin_terrains"
    ADMIN_RESERVATIONS = "admin_reservations"


class User(Base):
    """Modèle utilisateur avec authentification"""
    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint('email', name='uq_users_email'),
        UniqueConstraint('phone', name='uq_users_phone'),
        Index('idx_users_email', 'email'),
        Index('idx_users_phone', 'phone'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False)
    phone = Column(String(20), unique=True, nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    username = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.USER)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    is_phone_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    
    # Profile fields
    title = Column(String(10), nullable=True)  # Mme, M
    date_of_birth = Column(String(10), nullable=True)  # YYYY-MM-DD
    
    # Address fields
    address = Column(String(255), nullable=True)
    address2 = Column(String(255), nullable=True)
    postcode = Column(String(20), nullable=True)
    town = Column(String(100), nullable=True)
    country = Column(String(100), nullable=True)
    
    # Preferences
    email_newsletter = Column(Boolean, default=False)
    sms_newsletter = Column(Boolean, default=False)
    
    # Relations
    reservations = relationship("TerrainReservation", back_populates="user", cascade="all, delete-orphan")
    billets = relationship("Billet", back_populates="user", cascade="all, delete-orphan")
    paiements = relationship("Paiement", back_populates="user", cascade="all, delete-orphan")
    feedbacks = relationship("Feedback", back_populates="user", cascade="all, delete-orphan")
    equipes = relationship("Equipe", back_populates="createur", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User {self.username} ({self.email})>"


class Terrain(Base):
    """Modèle pour les terrains de foot"""
    __tablename__ = "terrains"
    __table_args__ = (
        Index('idx_terrains_nom', 'nom'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String(255), nullable=False, unique=True)
    description = Column(Text)
    capacite = Column(Integer, nullable=False)  # Nombre de places
    prix_par_heure = Column(DECIMAL(10, 2), nullable=False)
    image_url = Column(String(255), nullable=True)
    localisation = Column(String(255))
    type_surface = Column(String(50))  # "gazon", "synthetique", etc.
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    reservations = relationship("TerrainReservation", back_populates="terrain", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Terrain {self.nom}>"


class TerrainReservation(Base):
    """Modèle pour les réservations de terrain"""
    __tablename__ = "terrain_reservations"
    __table_args__ = (
        Index('idx_reservations_user_id', 'user_id'),
        Index('idx_reservations_terrain_id', 'terrain_id'),
        Index('idx_reservations_date_debut', 'date_debut'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    terrain_id = Column(Integer, ForeignKey("terrains.id"), nullable=False)
    date_debut = Column(DateTime, nullable=False)
    date_fin = Column(DateTime, nullable=False)
    nombre_personnes = Column(Integer, default=1)
    prix_total = Column(DECIMAL(10, 2), nullable=False)
    statut = Column(String(50), default="en_attente")  # en_attente, confirmee, payee, annulee, expiree, non_payee
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    user = relationship("User", back_populates="reservations")
    terrain = relationship("Terrain", back_populates="reservations")
    paiement = relationship("Paiement", back_populates="reservation", uselist=False, cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<TerrainReservation {self.id} - {self.statut}>"


class Match(Base):
    """Modèle pour les matchs au stade"""
    __tablename__ = "matchs"
    __table_args__ = (
        Index('idx_matchs_date', 'date_match'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String(255), nullable=False)
    description = Column(Text)
    equipe_1 = Column(String(255), nullable=False)
    equipe_2 = Column(String(255), nullable=False)
    date_match = Column(DateTime, nullable=False)
    localisation = Column(String(255))
    image_url = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    billeteries = relationship("Billeterie", back_populates="match", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Match {self.equipe_1} vs {self.equipe_2}>"


class Billeterie(Base):
    """Modèle pour la billeterie des matchs"""
    __tablename__ = "billeteries"
    __table_args__ = (
        Index('idx_billeteries_match_id', 'match_id'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    match_id = Column(Integer, ForeignKey("matchs.id"), nullable=False)
    type_billet = Column(String(100), nullable=False)  # "Normal", "VIP", "Enfant", etc.
    prix = Column(DECIMAL(10, 2), nullable=False)
    quota_total = Column(Integer, nullable=False)
    quota_disponible = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    match = relationship("Match", back_populates="billeteries")
    billets = relationship("Billet", back_populates="billeterie", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Billeterie {self.type_billet} - {self.quota_disponible} places>"


class Billet(Base):
    """Modèle pour les billets individuels"""
    __tablename__ = "billets"
    __table_args__ = (
        Index('idx_billets_user_id', 'user_id'),
        Index('idx_billets_billeterie_id', 'billeterie_id'),
        UniqueConstraint('qr_code', name='uq_billets_qr_code'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    billeterie_id = Column(Integer, ForeignKey("billeteries.id"), nullable=False)
    numero_billet = Column(String(50), unique=True, nullable=False)
    qr_code = Column(String(500), unique=True, nullable=False)
    prix = Column(DECIMAL(10, 2), nullable=False)
    statut = Column(String(50), default="valide")  # valide, utilise, annule, expire
    date_achat = Column(DateTime, default=datetime.utcnow)
    date_utilisation = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    user = relationship("User", back_populates="billets")
    billeterie = relationship("Billeterie", back_populates="billets")
    paiement = relationship("Paiement", back_populates="billet", uselist=False)
    
    def __repr__(self):
        return f"<Billet {self.numero_billet} - {self.statut}>"


class Paiement(Base):
    """Modèle pour les paiements"""
    __tablename__ = "paiements"
    __table_args__ = (
        Index('idx_paiements_user_id', 'user_id'),
        UniqueConstraint('reference_transaction', name='uq_paiements_ref'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    reference_transaction = Column(String(255), unique=True, nullable=False)
    montant = Column(DECIMAL(10, 2), nullable=False)
    devise = Column(String(3), default="XOF")  # Franc CFA
    methode = Column(String(50), nullable=False)  # "wave", "orange_money", "carte"
    statut = Column(String(50), default="en_attente")  # en_attente, complete, echoue, remboursee
    reservation_id = Column(Integer, ForeignKey("terrain_reservations.id"), nullable=True)
    billet_id = Column(Integer, ForeignKey("billets.id"), nullable=True)
    date_transaction = Column(DateTime, default=datetime.utcnow)
    date_confirmation = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    user = relationship("User", back_populates="paiements")
    reservation = relationship("TerrainReservation", back_populates="paiement")
    billet = relationship("Billet", back_populates="paiement")
    
    def __repr__(self):
        return f"<Paiement {self.reference_transaction} - {self.statut}>"


class Feedback(Base):
    """Modèle pour les retours/feedback des utilisateurs"""
    __tablename__ = "feedbacks"
    __table_args__ = (
        Index('idx_feedbacks_user_id', 'user_id'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    titre = Column(String(255), nullable=False)
    contenu = Column(Text, nullable=False)
    note = Column(Integer, default=5)  # Note de 1 à 5
    categorie = Column(String(50))  # "terrain", "service", "general", etc.
    statut = Column(String(50), default="non_lu")  # non_lu, lu, traite
    reponse = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    user = relationship("User", back_populates="feedbacks")
    
    def __repr__(self):
        return f"<Feedback {self.titre} - {self.note}/5>"


class Equipe(Base):
    """Modèle pour les équipes/groupes (réservations groupées)"""
    __tablename__ = "equipes"
    __table_args__ = (
        Index('idx_equipes_createur_id', 'createur_id'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String(255), nullable=False)
    description = Column(Text)
    createur_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    nombre_membres = Column(Integer, default=1)
    couleur_maillot = Column(String(7), nullable=True)  # Code hex #RRGGBB
    logo_url = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    createur = relationship("User", back_populates="equipes")
    
    def __repr__(self):
        return f"<Equipe {self.nom}>"


class Session(Base):
    """Modèle pour la gestion des sessions"""
    __tablename__ = "sessions"
    __table_args__ = (
        Index('idx_sessions_user_id', 'user_id'),
        UniqueConstraint('session_token', name='uq_sessions_token'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    session_token = Column(String(500), unique=True, nullable=False)
    ip_address = Column(String(50))
    user_agent = Column(String(500))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)
    last_activity = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<Session {self.user_id}>"


class PasswordResetToken(Base):
    """Modèle pour les tokens de réinitialisation de mot de passe"""
    __tablename__ = "password_reset_tokens"
    __table_args__ = (
        Index('idx_reset_tokens_user_id', 'user_id'),
        UniqueConstraint('token', name='uq_reset_tokens_token'),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    token = Column(String(255), unique=True, nullable=False)
    is_used = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)
    used_at = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<PasswordResetToken user_id={self.user_id}>"
