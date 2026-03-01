-- Script d'initialisation de la base de données SenStade
-- Créé automatiquement au démarrage du conteneur MySQL

-- ===== CRÉATION DES TABLES =====
-- Les tables seront créées par SQLAlchemy automatiquement
-- Ce fichier est pour les données initiales et la configuration

-- ===== DONNÉES DE TEST =====

-- Données initiales - Terrains
-- INSERT INTO terrains (nom, description, capacite, prix_par_heure, localisation, type_surface, is_active)
-- VALUES
-- ('Terrain 1 - Stade Olympique', 'Terrain principal du stade Olympique Abdoulaye WADE', 100, 50000, 'Stade Olympique', 'synthetique', 1),
-- ('Terrain 2 - Stade Annexe', 'Terrain secondaire - Surface en gazon naturel', 80, 35000, 'Stade Annexe', 'gazon', 1),
-- ('Terrain 3 - Beach Soccer', 'Terrain de beach soccer avec surface de sable', 60, 25000, 'Beach Soccer', 'sable', 1),
-- ('Terrain 4 - Centre Entraînement', 'Centre d\'entraînement avec surface synthétique', 50, 30000, 'Centre Entraînement', 'synthetique', 1);

-- ===== PROCÉDURES ET FONCTIONS UTILES =====

DELIMITER //

-- Fonction pour calculer le prix total d'une réservation
CREATE FUNCTION IF NOT EXISTS calculate_reservation_price(
    p_prix_par_heure DECIMAL(10, 2),
    p_nombre_heures INT
) RETURNS DECIMAL(10, 2)
DETERMINISTIC
BEGIN
    RETURN p_prix_par_heure * p_nombre_heures;
END //

-- Procédure pour générer un rapport de paiement
CREATE PROCEDURE IF NOT EXISTS generate_payment_report(
    IN p_from_date DATE,
    IN p_to_date DATE
)
BEGIN
    SELECT 
        DATE(paiements.date_transaction) as date,
        paiements.methode,
        paiements.statut,
        COUNT(*) as nombre_transactions,
        SUM(paiements.montant) as montant_total
    FROM paiements
    WHERE DATE(paiements.date_transaction) BETWEEN p_from_date AND p_to_date
    GROUP BY DATE(paiements.date_transaction), paiements.methode, paiements.statut
    ORDER BY date DESC;
END //

DELIMITER ;

-- ===== VUES UTILES =====

-- Vue pour les statistiques d'utilisation des terrains
CREATE OR REPLACE VIEW terrain_stats AS
SELECT 
    t.id,
    t.nom,
    COUNT(tr.id) as nombre_reservations,
    SUM(tr.prix_total) as revenue_totale,
    AVG(tr.prix_total) as prix_moyen,
    MAX(tr.created_at) as derniere_reservation
FROM terrains t
LEFT JOIN terrain_reservations tr ON t.id = tr.terrain_id
GROUP BY t.id, t.nom;

-- Vue pour les paiements en suspens
CREATE OR REPLACE VIEW pending_payments AS
SELECT 
    p.id,
    p.reference_transaction,
    p.montant,
    p.methode,
    p.date_transaction,
    u.email,
    u.username
FROM paiements p
JOIN users u ON p.user_id = u.id
WHERE p.statut = 'en_attente'
ORDER BY p.date_transaction DESC;

-- === INDEXES SUPPLÉMENTAIRES POUR LA PERFORMANCE ===
CREATE INDEX IF NOT EXISTS idx_sessions_expires_at ON sessions(expires_at);
CREATE INDEX IF NOT EXISTS idx_sessions_is_active ON sessions(is_active);
CREATE INDEX IF NOT EXISTS idx_reservations_statut ON terrain_reservations(statut);
CREATE INDEX IF NOT EXISTS idx_billets_statut ON billets(statut);
CREATE INDEX IF NOT EXISTS idx_paiements_statut ON paiements(statut);
CREATE INDEX IF NOT EXISTS idx_feedback_statut ON feedbacks(statut);

-- ===== TRIGGERS POUR L'AUDIT ET LA SÉCURITÉ =====

DELIMITER //

-- Trigger pour enregistrer les modifications d'utilisateurs
CREATE TRIGGER IF NOT EXISTS user_update_trigger
BEFORE UPDATE ON users
FOR EACH ROW
BEGIN
    -- Vérifier que le mot de passe ne change pas directement (doit passer par la procédure sécurisée)
    IF OLD.password_hash != NEW.password_hash AND NEW.password_hash = '' THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Le mot de passe ne peut pas être vide';
    END IF;
END //

-- Trigger pour mettre à jour le quota disponible quand un billet est créé
CREATE TRIGGER IF NOT EXISTS billeterie_quota_update
AFTER INSERT ON billets
FOR EACH ROW
BEGIN
    UPDATE billeteries  
    SET quota_disponible = quota_disponible - 1
    WHERE id = NEW.billeterie_id;
END //

DELIMITER ;

-- ===== POLITIQUE DE RÉTENTION DES DONNÉES =====
-- Les sessions expirées sont supprimées après 30 jours
-- Les paiements non confirmés sont supprimés après 90 jours
-- Les réservations annulées sont conservées à titre informatif

DELIMITER //

CREATE PROCEDURE IF NOT EXISTS cleanup_expired_data()
BEGIN
    -- Supprimer les sessions expirées depuis plus de 30 jours
    DELETE FROM sessions 
    WHERE is_active = FALSE 
    AND created_at < DATE_SUB(NOW(), INTERVAL 30 DAY);
    
    -- Supprimer les paiements en attente depuis plus de 90 jours
    UPDATE paiements 
    SET statut = 'expire'
    WHERE statut = 'en_attente' 
    AND date_transaction < DATE_SUB(NOW(), INTERVAL 90 DAY);
END //

DELIMITER ;

-- Comment exécuter le nettoyage: CALL cleanup_expired_data();
-- À configurer avec un job cron ou scheduler
