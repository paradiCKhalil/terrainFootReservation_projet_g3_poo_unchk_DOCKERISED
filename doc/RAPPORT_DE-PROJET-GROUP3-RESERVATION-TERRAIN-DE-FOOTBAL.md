# Rapport du Projet : Plateforme de Réservation de Terrain de Football
## SenStade - Groupe 3
### Master 1 - Système Réseau et Infrastructure Virtuelle (SRIV)

---

## Informations Institutionnelles

**Université** : UNIVERSITÉ NUMÉRIQUE CHEIKH HAMIDOU KANE  
**Formation** : Master 1 Système Réseau & Infrastructure Virtuelle (SRIV)  
**Module** : Programmation Orientée Objet (POO)  
**Année Académique** : 2025-2026

---

## Table des matières
1. [Informations Institutionnelles](#informations-institutionnelles)
2. [Membres du Groupe 3](#membres-du-groupe-3)
3. [Introduction](#introduction)
4. [Cahier des Charges](#cahier-des-charges)
5. [Architecture du Système](#architecture-du-système)
6. [Modèle Relationnel](#modèle-relationnel)
7. [Entités et Attributs](#entités-et-attributs)
8. [Fonctionnalités](#fonctionnalités)
9. [Stack Technologique](#stack-technologique)
10. [Pertinence de la Dockerisation](#pertinence-de-la-dockerisation)
11. [Structure du Projet](#structure-du-projet)
12. [Guide de Démarrage et Installation](#guide-de-démarrage-et-installation)
13. [Conclusion](#conclusion)

---

## Membres du Groupe 3

| Nom | Email |
|-----|-------|
| Sidy DIAGNE | sidy.diagne@unchk.edu.sn |
| Seckou DIEBATE | seckou.diebate@unchk.edu.sn |
| Modou DIOUF | modou.diouf14@unchk.edu.sn |
| Dome FAYE | dome.faye@unchk.edu.sn |
| Coumba NGOM | coumba.ngom3@unchk.edu.sn |
| Ibrahima Khalil SECK | ibrahimakhalil.seck@unchk.edu.sn |

---

## Introduction

Ce rapport présente le projet de développement d'une **plateforme web de réservation de terrain de football** (SenStade) réalisé dans le cadre du cursus Master 1 en Système Réseau et Infrastructure Virtuelle (SRIV) à l'Université Numérique Cheikh Hamidou Kane.

Le projet repose sur les principes de la **Programmation Orientée Objet (POO)** et utilise une architecture moderne avec une base de données relationnelle, une API REST et une interface web responsive.

---

## Cahier des Charges

### Objectifs Généraux

Développer une plateforme en ligne complète permettant :
- **Aux utilisateurs** : de réserver des terrains de football en ligne
- **Aux gestionnaires** : de gérer les réservations et les paiements
- **À tous** : d'accéder aux services via une interface web intuitove

### Fonctionnalités Principales

#### 1. **Gestion des Réservations**
- ✅ Sélection d'un terrain + horaire
- ✅ Confirmation, modification ou annulation de réservation
- ✅ Gestion du statut des réservations (en attente, confirmée, payée, annulée)
- ✅ Affichage de l'historique des réservations

#### 2. **Gestion des Paiements**
- ✅ Enregistrement des paiements
- ✅ Suivi du statut des paiements
- ✅ Intégration avec les méthodes de paiement
- ✅ Génération des reçus et factures

#### 3. **Système de Feedback**
- ✅ Notation et commentaires sur les terrains
- ✅ Évaluation du service
- ✅ Archive des retours utilisateurs

#### 4. **Rôles et Permissions**

##### Utilisateur Standard (USER)
- Créer une réservation
- Modifier/Annuler sa réservation
- Effectuer un paiement
- Laisser un feedback
- Consulter son profil et historique

##### Gestionnaire/Administrateur (ADMIN)
- Valider une réservation
- Annuler/Modifier une réservation
- Consulter la liste complète des réservations
- Vérifier la situation des paiements
- Gérer les terrains
- Consulter les statistiques

---

## Architecture du Système

### Architecture en Couches

```
┌─────────────────────────────────────┐
│     COUCHE PRÉSENTATION             │
│   (Frontend - HTML/CSS/JavaScript)  │
└──────────────────┬──────────────────┘
                   │
┌──────────────────▼──────────────────┐
│   COUCHE API REST (FastAPI)         │
│   Authentification, Routes          │
└──────────────────┬──────────────────┘
                   │
┌──────────────────▼──────────────────┐
│   COUCHE SERVICES (Métier)          │
│ - AuthService   - ReservationSvc    │
│ - PaymentSvc    - FeedbackSvc       │
│ - SecuritySvc   - TeamSvc           │
└──────────────────┬──────────────────┘
                   │
┌──────────────────▼──────────────────┐
│   COUCHE MODÈLES (ORM SQLAlchemy)   │
│ - User, Terrain, TerrainReservation │
│ - Paiement, Feedback, Billet, etc.  │
└──────────────────┬──────────────────┘
                   │
┌──────────────────▼──────────────────┐
│   BASE DE DONNÉES (MySQL 8.0)       │
│   Tables relationnelles avec index  │
└─────────────────────────────────────┘
```

### Déploiement

- **Containerisation** : Docker & Docker Compose
- **Serveur Web** : Nginx (reverse proxy)
- **Serveur API** : Uvicorn + FastAPI
- **Base de Données** : MySQL 8.0
- **Certificats SSL** : Support HTTPS

---

## Modèle Relationnel

### Diagramme Entité-Association (Mermaid)

```mermaid
erDiagram
    USERS ||--o{ TERRAIN_RESERVATIONS : creates
    USERS ||--o{ PAIEMENTS : makes
    USERS ||--o{ FEEDBACKS : writes
    USERS ||--o{ BILLETS : purchases
    USERS ||--o{ EQUIPES : creates
    
    TERRAINS ||--o{ TERRAIN_RESERVATIONS : "has"
    
    TERRAIN_RESERVATIONS ||--|| PAIEMENTS : "generates"
    
    MATCHS ||--o{ BILLETERIES : "has"
    BILLETERIES ||--o{ BILLETS : "contains"
    BILLETS ||--o{ USERS : "belongs"
    
    FEEDBACKS ||--o{ TERRAINS : "about"
    EQUIPES ||--o{ USERS : "has_members"

    USERS {
        int id PK
        string email UK
        string phone UK
        string username UK
        string password_hash
        string first_name
        string last_name
        enum role
        boolean is_active
        boolean is_verified
        datetime created_at
        datetime updated_at
    }

    TERRAINS {
        int id PK
        string nom UK
        text description
        int capacite
        decimal prix_par_heure
        string image_url
        string localisation
        string type_surface
        boolean is_active
        datetime created_at
    }

    TERRAIN_RESERVATIONS {
        int id PK
        int user_id FK
        int terrain_id FK
        datetime date_debut
        datetime date_fin
        int nombre_personnes
        decimal prix_total
        string statut
        text notes
        datetime created_at
    }

    PAIEMENTS {
        int id PK
        int user_id FK
        int reservation_id FK
        decimal montant
        string methode
        string statut
        string reference
        datetime date_paiement
    }

    FEEDBACKS {
        int id PK
        int user_id FK
        int terrain_id FK
        int note
        text commentaire
        datetime created_at
    }

    MATCHS {
        int id PK
        string nom
        string equipe_1
        string equipe_2
        datetime date_match
        string localisation
        datetime created_at
    }

    BILLETERIES {
        int id PK
        int match_id FK
        string type_billet
        decimal prix
        int quota_total
        int quota_disponible
    }

    BILLETS {
        int id PK
        int user_id FK
        int billeterie_id FK
        string numero_billet UK
        string qr_code UK
        decimal prix
        string statut
        datetime date_achat
    }

    EQUIPES {
        int id PK
        int createur_id FK
        string nom
        text description
        datetime created_at
    }
```

### Description des Relations

| Relation | Cardinalité | Description |
|----------|-------------|-------------|
| USERS → TERRAIN_RESERVATIONS | 1..N | Un utilisateur peut créer plusieurs réservations |
| USERS → PAIEMENTS | 1..N | Un utilisateur peut effectuer plusieurs paiements |
| USERS → FEEDBACKS | 1..N | Un utilisateur peut laisser plusieurs commentaires |
| USERS → BILLETS | 1..N | Un utilisateur peut acheter plusieurs billets |
| TERRAINS → TERRAIN_RESERVATIONS | 1..N | Un terrain peut être réservé plusieurs fois |
| TERRAIN_RESERVATIONS → PAIEMENTS | 1..1 | Une réservation génère un paiement |
| MATCHS → BILLETERIES | 1..N | Un match a plusieurs types de billeterie |
| BILLETERIES → BILLETS | 1..N | Une billeterie contient plusieurs billets |

---

## Entités et Attributs

### 1. **USERS** (Utilisateurs)

| Attribut | Type | Contrainte | Description |
|----------|------|-----------|-------------|
| id | INT | PK, AUTO_INCREMENT | Identifiant unique |
| email | VARCHAR(255) | UNIQUE, NOT NULL | Adresse email |
| phone | VARCHAR(20) | UNIQUE, NOT NULL | Numéro de téléphone |
| username | VARCHAR(100) | UNIQUE, NOT NULL | Nom d'utilisateur |
| password_hash | VARCHAR(255) | NOT NULL | Mot de passe hashé (bcrypt) |
| first_name | VARCHAR(100) | NOT NULL | Prénom |
| last_name | VARCHAR(100) | NOT NULL | Nom |
| role | ENUM | DEFAULT 'user' | Rôle (user, admin_full, admin_billets, admin_terrains, admin_reservations) |
| is_active | BOOLEAN | DEFAULT TRUE | Compte actif ou non |
| is_verified | BOOLEAN | DEFAULT FALSE | Email vérifié |
| is_phone_verified | BOOLEAN | DEFAULT FALSE | Téléphone vérifié |
| title | VARCHAR(10) | NULLABLE | Titre (M, Mme) |
| date_of_birth | VARCHAR(10) | NULLABLE | Date de naissance |
| address | VARCHAR(255) | NULLABLE | Adresse |
| postcode | VARCHAR(20) | NULLABLE | Code postal |
| town | VARCHAR(100) | NULLABLE | Ville |
| country | VARCHAR(100) | NULLABLE | Pays |
| email_newsletter | BOOLEAN | DEFAULT FALSE | S'abonner à la newsletter |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Date de création |
| updated_at | DATETIME | ON UPDATE CURRENT_TIMESTAMP | Date de mise à jour |
| last_login | DATETIME | NULLABLE | Dernière connexion |

**Indices** : idx_users_email, idx_users_phone

---

### 2. **TERRAINS** (Terrains de Football)

| Attribut | Type | Contrainte | Description |
|----------|------|-----------|-------------|
| id | INT | PK, AUTO_INCREMENT | Identifiant unique |
| nom | VARCHAR(255) | UNIQUE, NOT NULL | Nom du terrain |
| description | TEXT | NULLABLE | Description détaillée |
| capacite | INT | NOT NULL | Nombre de places disponibles |
| prix_par_heure | DECIMAL(10,2) | NOT NULL | Tarif horaire |
| image_url | VARCHAR(255) | NULLABLE | URL de l'image |
| localisation | VARCHAR(255) | NULLABLE | Localisation géographique |
| type_surface | VARCHAR(50) | NULLABLE | Type de surface (gazon, synthétique) |
| is_active | BOOLEAN | DEFAULT TRUE | Terrain disponible |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Date de création |
| updated_at | DATETIME | ON UPDATE CURRENT_TIMESTAMP | Date de mise à jour |

**Indices** : idx_terrains_nom

---

### 3. **TERRAIN_RESERVATIONS** (Réservations de Terrain)

| Attribut | Type | Contrainte | Description |
|----------|------|-----------|-------------|
| id | INT | PK, AUTO_INCREMENT | Identifiant unique |
| user_id | INT | FK(users.id), NOT NULL | Utilisateur réservant |
| terrain_id | INT | FK(terrains.id), NOT NULL | Terrain réservé |
| date_debut | DATETIME | NOT NULL | Date et heure de début |
| date_fin | DATETIME | NOT NULL | Date et heure de fin |
| nombre_personnes | INT | DEFAULT 1 | Nombre de personnes |
| prix_total | DECIMAL(10,2) | NOT NULL | Montant total |
| statut | VARCHAR(50) | DEFAULT 'en_attente' | État de la réservation (en_attente, confirmée, payée, annulée, expirée, non_payée) |
| notes | TEXT | NULLABLE | Notes particulières |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Date de création |
| updated_at | DATETIME | ON UPDATE CURRENT_TIMESTAMP | Date de mise à jour |

**Indices** : idx_reservations_user_id, idx_reservations_terrain_id, idx_reservations_date_debut

---

### 4. **PAIEMENTS** (Paiements)

| Attribut | Type | Contrainte | Description |
|----------|------|-----------|-------------|
| id | INT | PK, AUTO_INCREMENT | Identifiant unique |
| user_id | INT | FK(users.id), NOT NULL | Utilisateur payeur |
| reservation_id | INT | FK(terrain_reservations.id), NOT NULL | Réservation associée |
| montant | DECIMAL(10,2) | NOT NULL | Montant payé |
| methode | VARCHAR(50) | NOT NULL | Méthode de paiement |
| statut | VARCHAR(50) | NOT NULL | État du paiement |
| reference | VARCHAR(100) | NULLABLE | Référence de transaction |
| date_paiement | DATETIME | DEFAULT CURRENT_TIMESTAMP | Date du paiement |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Date de création |

---

### 5. **FEEDBACKS** (Retours et Avis)

| Attribut | Type | Contrainte | Description |
|----------|------|-----------|-------------|
| id | INT | PK, AUTO_INCREMENT | Identifiant unique |
| user_id | INT | FK(users.id), NOT NULL | Utilisateur auteur |
| terrain_id | INT | FK(terrains.id), NOT NULL | Terrain évalué |
| note | INT | NOT NULL (1-5) | Note de satisfaction |
| commentaire | TEXT | NOT NULL | Avis textuel |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Date de création |

---

### 6. **MATCHS** (Matchs de Football)

| Attribut | Type | Contrainte | Description |
|----------|------|-----------|-------------|
| id | INT | PK, AUTO_INCREMENT | Identifiant unique |
| nom | VARCHAR(255) | NOT NULL | Titre du match |
| description | TEXT | NULLABLE | Description |
| equipe_1 | VARCHAR(255) | NOT NULL | Équipe 1 |
| equipe_2 | VARCHAR(255) | NOT NULL | Équipe 2 |
| date_match | DATETIME | NOT NULL | Date et heure du match |
| localisation | VARCHAR(255) | NULLABLE | Lieu du match |
| image_url | VARCHAR(255) | NULLABLE | Image promotionnelle |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Date de création |

**Indices** : idx_matchs_date

---

### 7. **BILLETERIES** (Types de Billets)

| Attribut | Type | Contrainte | Description |
|----------|------|-----------|-------------|
| id | INT | PK, AUTO_INCREMENT | Identifiant unique |
| match_id | INT | FK(matchs.id), NOT NULL | Match associé |
| type_billet | VARCHAR(100) | NOT NULL | Type de billet (Normal, VIP, Enfant) |
| prix | DECIMAL(10,2) | NOT NULL | Prix unitaire |
| quota_total | INT | NOT NULL | Nombre total de billets |
| quota_disponible | INT | NOT NULL | Billets disponibles |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Date de création |

**Indices** : idx_billeteries_match_id

---

### 8. **BILLETS** (Billets Individuels)

| Attribut | Type | Contrainte | Description |
|----------|------|-----------|-------------|
| id | INT | PK, AUTO_INCREMENT | Identifiant unique |
| user_id | INT | FK(users.id), NOT NULL | Propriétaire du billet |
| billeterie_id | INT | FK(billeteries.id), NOT NULL | Type de billet |
| numero_billet | VARCHAR(50) | UNIQUE, NOT NULL | Numéro unique |
| qr_code | VARCHAR(500) | UNIQUE, NOT NULL | Code QR pour validation |
| prix | DECIMAL(10,2) | NOT NULL | Prix d'achat |
| statut | VARCHAR(50) | DEFAULT 'valide' | État (valide, utilisé, annulé, expiré) |
| date_achat | DATETIME | DEFAULT CURRENT_TIMESTAMP | Date d'achat |
| date_utilisation | DATETIME | NULLABLE | Date d'utilisation |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Date de création |

**Indices** : idx_billets_user_id, idx_billets_billeterie_id

---

### 9. **EQUIPES** (Équipes/Associations)

| Attribut | Type | Contrainte | Description |
|----------|------|-----------|-------------|
| id | INT | PK, AUTO_INCREMENT | Identifiant unique |
| createur_id | INT | FK(users.id), NOT NULL | Créateur de l'équipe |
| nom | VARCHAR(255) | UNIQUE, NOT NULL | Nom de l'équipe |
| description | TEXT | NULLABLE | Description |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Date de création |

---

## Fonctionnalités

### 1. **Modules Utilisateurs**

#### A. Authentification et Inscription
- ✅ Inscription avec validation des données
- ✅ Hachage sécurisé du mot de passe (bcrypt)
- ✅ Connexion/Déconnexion
- ✅ Gestion de session
- ✅ Récupération de mot de passe oublié

#### B. Gestion du Profil
- ✅ Modification du profil utilisateur
- ✅ Changement de mot de passe
- ✅ Changement d'email/téléphone
- ✅ Préférences de notification

#### C. Dashboard Utilisateur
- ✅ Historique des réservations
- ✅ État des paiements
- ✅ Mes avis et commentaires
- ✅ Mes billets

---

### 2. **Module Réservation de Terrains**

#### Pour l'Utilisateur
1. **Consulter les terrains disponibles**
   - Liste de tous les terrains avec photos
   - Filtrage par localisation, capacité, prix
   - Détails du terrain (description, tarifs)

2. **Créer une réservation**
   - Sélectionner un terrain
   - Choisir date et horaire
   - Vérifier la disponibilité
   - Consulter le prix total
   - Confirmer la réservation

3. **Gérer la réservation**
   - Modifier les horaires avant confirmation
   - Annuler une réservation
   - Consulter le statut

#### Pour l'Administrateur
- ✅ Valider une réservation
- ✅ Modifier une réservation
- ✅ Annuler une réservation avec notification
- ✅ Consulter liste complète des réservations
- ✅ Filtrer par statut, terrain, utilisateur, date
- ✅ Générer des rapports

---

### 3. **Module Paiements**

#### Fonctionnalités
- ✅ Enregistrement des paiements
- ✅ Suivi de l'état du paiement
- ✅ Gestion des méthodes de paiement
- ✅ Génération de reçus/factures
- ✅ Historique des transactions

#### États de Paiement
- **En attente** : Réservation créée, attente de paiement
- **Payé** : Paiement confirmé
- **Remboursé** : Paiement annulé et remboursé
- **Échoué** : Paiement refusé

---

### 4. **Module Feedback**

#### Utilisateur
- ✅ Noter un terrain (1-5 étoiles)
- ✅ Laisser un commentaire
- ✅ Consulter les avis d'autres utilisateurs

#### Administrateur
- ✅ Consulter tous les avis
- ✅ Voir les statistiques d'avis par terrain
- ✅ Modérer si nécessaire

---

### 5. **Module Billeterie (Matchs)**

#### Utilisateur
- ✅ Consulter les matchs programmés
- ✅ Acheter des billets
- ✅ Recevoir code QR
- ✅ Télécharger billet en PDF

#### Administrateur
- ✅ Créer des matchs
- ✅ Gérer les billeteries
- ✅ Consulter les ventes
- ✅ Valider les billets à l'entrée

---

### 6. **Module Équipes**

- ✅ Créer une équipe
- ✅ Ajouter des membres
- ✅ Gérer les réservations d'équipe
- ✅ Voir les statistiques

---

## Rôles et Permissions

### 1. **USER** (Utilisateur Standard)
| Action | Permission |
|--------|-----------|
| Consulter terrains | ✅ |
| Créer réservation | ✅ |
| Modifier sa réservation | ✅ |
| Annuler sa réservation | ✅ |
| Payer une réservation | ✅ |
| Laisser un avis | ✅ |
| Acheter des billets | ✅ |
| Créer équipe | ✅ |
| Voir ses données | ✅ |

### 2. **ADMIN_FULL** (Administrateur Complet)
| Action | Permission |
|--------|-----------|
| Toutes les actions USER | ✅ |
| Valider réservation | ✅ |
| Modifier réservation | ✅ |
| Annuler réservation | ✅ |
| Gérer terrains | ✅ |
| Voir tous les paiements | ✅ |
| Gérer les matchs | ✅ |
| Voir statistiques | ✅ |
| Gérer utilisateurs | ✅ |

### 3. **ADMIN_RESERVATIONS** (Admin Réservations)
| Action | Permission |
|--------|-----------|
| Valider réservation | ✅ |
| Modifier réservation | ✅ |
| Annuler réservation | ✅ |
| Voir liste réservations | ✅ |

### 4. **ADMIN_TERRAINS** (Admin Terrains)
| Action | Permission |
|--------|-----------|
| Gérer terrains | ✅ |
| Voir les avis | ✅ |
| Consulter disponibilités | ✅ |

### 5. **ADMIN_BILLETS** (Admin Billeterie)
| Action | Permission |
|--------|-----------|
| Gérer matchs | ✅ |
| Gérer billets | ✅ |
| Valider billets | ✅ |

---

## Stack Technologique

### Backend
- **Framework** : FastAPI (Python 3.10+)
- **ORM** : SQLAlchemy 2.0
- **Base de Données** : MySQL 8.0
- **Authentification** : JWT (JSON Web Token)
- **Chiffrement** : bcrypt pour les mots de passe
- **Code QR** : qrcode + PIL
- **Validation** : Pydantic

### Frontend
- **HTML5** : Structure web standard
- **CSS3** : Responsive design
- **JavaScript** : Logique client (async/await, fetch API)
- **Bootstrap** : Framework CSS optionnel

### Infrastructure
- **Containerisation** : Docker
- **Orchestration** : Docker Compose
- **Serveur Web** : Nginx (reverse proxy)
- **Serveur ASGI** : Uvicorn
- **Certificats SSL** : Support HTTPS

### Outils de Développement
- **Versioning** : Git
- **Package Manager** : pip
- **Documentation** : Python docstrings

---

## Structure du Projet

```
terrainFootReservation_projet_g3_poo_unchk_DOCKERISED/
│
├── App/
│   ├── front/                    # Interface utilisateur
│   │   ├── admin.html           # Panel d'administration
│   │   ├── app.html             # App principale
│   │   ├── index.html           # Page d'accueil
│   │   └── assets/
│   │       ├── css/
│   │       │   └── style.css
│   │       ├── js/
│   │       │   ├── admin.js     # Logique admin
│   │       │   ├── api.js       # Client API
│   │       │   ├── app.js       # Logique app
│   │       │   └── auth.js      # Authentification
│   │       └── contents/
│   │           └── uploads/     # Images, logos, QR codes
│   │
│   ├── includes/                 # Modèles ORM
│   │   ├── __init__.py
│   │   └── models.py            # Définition des entités
│   │
│   ├── services/                 # Logique métier
│   │   ├── __init__.py
│   │   ├── auth.py              # Service d'authentification
│   │   ├── security.py          # Service de sécurité
│   │   ├── reservation.py       # Gestion réservations
│   │   ├── payment.py           # Gestion paiements
│   │   ├── feedback.py          # Gestion avis
│   │   └── team.py              # Gestion équipes
│   │
│   └── www/                      # Configuration & Routes
│       ├── __init__.py
│       ├── config.py           # Configuration de l'app
│       ├── database.py         # Gestion BD
│       ├── routes.py           # Routes API
│       ├── admin_routes.py     # Routes admin
│       ├── feedback_team_routes.py
│       ├── senstade.py         # Point d'entrée FastAPI
│       └── credentials_generator.py
│
├── Database/
│   ├── init.sql                # Script initiales
│   └── migrate_users_table.sql # Migrations
│
├── backups/
│   └── db_backup_*.sql         # Sauvegardes BD
│
├── certs/                       # Certificats SSL
│
├── logs/                        # Fichiers journaux
│
├── docker-compose.yml           # Orchestration conteneurs
├── Dockerfile                   # Image Docker
├── Makefile                     # Automatisation
├── nginx.conf                   # Configuration Nginx
├── requirements.txt             # Dépendances Python
└── start.sh                     # Script de démarrage
```

### Fichiers Clés

**requirements.txt** - Dépendances principales :
```
fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
pymysql==1.1.0
pydantic==2.5.0
cryptography==41.0.7
bcrypt==4.0.1
python-jose[cryptography]==3.3.0
qrcode[pil]==7.4.2
```

---

## Flux de Processus Clés

### 1. **Flux de Réservation de Terrain**

```
┌─────────────────────────────────────────────────────────┐
│ 1. Utilisateur consulte terrains disponibles            │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│ 2. Sélectionne terrain + date/horaire                   │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│ 3. Système calcule prix total                           │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│ 4. Utilisateur confirme réservation                     │
│    Statut = "en_attente"                                │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│ 5. Administrateur valide réservation                    │
│    Statut = "confirmée"                                 │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│ 6. Utilisateur effectue paiement                        │
│    Paiement créé + Statut = "payé"                      │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│ 7. Réservation confirmée et payée                       │
│    Statut = "payée"                                     │
└─────────────────────────────────────────────────────────┘
```

### 2. **Flux de Paiement**

```
Réservation créée
    ↓
    ├─→ [Utilisateur] Effectue paiement
    │         ↓
    │   Paiement enregistré
    │         ↓
    │   Statut: "en_attente" → "payé" ou "échoué"
    │         ↓
    │   Si payé: Email de confirmation
    │
    ├─→ [Admin] Reçoit notification
    │         ↓
    │   Peut valider/rejeter
    │         ↓
    │   Mise à jour statut paiement
    │
    └─→ Génération reçu/facture
```

### 3. **Flux d'Authentification**

```
┌─────────────────────────────────────────────────────────┐
│ 1. Utilisateur saisit email/password                    │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│ 2. Système recherche utilisateur par email              │
└──────────────────────┬──────────────────────────────────┘
                       │
              ┌────────┴────────┐
              │                 │
         Trouvé              Non trouvé
              │                 │
    ┌─────────▼────────┐  ┌──────▼──────────┐
    │ Vérifier pwd     │  │ Erreur login    │
    │ (bcrypt)         │  │ (401)           │
    └────────┬─────────┘  └─────────────────┘
             │
        Correct
             │
    ┌────────▼──────────────────┐
    │ Générer JWT token         │
    │ + Créer session           │
    └────────┬───────────────────┘
             │
    ┌────────▼──────────────────┐
    │ Retourner token           │
    │ Redirection dashboard     │
    └───────────────────────────┘
```

---

## Sécurité

### Mesures Implémentées

1. **Authentification**
   - JWT (JSON Web Token) avec expiration
   - Refresh tokens
   - Session avec HttpOnly cookies

2. **Chiffrement**
   - Mots de passe hashés avec bcrypt
   - Champs sensibles chiffrés en base
   - support HTTPS/SSL

3. **Contrôle d'Accès**
   - RBAC (Role-Based Access Control)
   - Validation des permissions par endpoint
   - Protection CSRF

4. **Validation**
   - Pydantic pour validation des données
   - Email validator
   - Sanitization des entrées utilisateur

5. **Base de Données**
   - Préparé statements (SQLAlchemy ORM)
   - Protection contre les injections SQL
   - Indices pour performance

---

## Statistiques du Projet

| Élément | Quantité |
|---------|----------|
| Tables de données | 9 |
| Entités (Modèles) | 9 |
| Routes API | 30+ |
| Rôles utilisateur | 5 |
| Fonctionnalités principales | 6 |
| Pages frontend | 3 |
| Services métier | 6 |

---

## Points Forts du Projet

✅ **Architecture POO bien structurée** - Séparation claire des responsabilités
✅ **ORM SQLAlchemy** - Gestion sûre et efficace de la BD
✅ **API RESTful complète** - Endpoints bien organisés
✅ **Authentification sécurisée** - JWT + bcrypt
✅ **Système de rôles flexible** - RBAC avec 5 niveaux
✅ **Dockerisé** - Déploiement facile et reproductible
✅ **Scalable** - Prêt pour montée en charge
✅ **Frontend responsive** - HTML/CSS/JS standard

---

## Défis Techniques Résolus

1. **Gestion des créneaux horaires** - Système de vérification de disponibilité
2. **Paiements** - Intégration sécurisée des transactions
3. **Génération de codes QR** - Pour les billets
4. **Authentification JWT** - Tokens avec expiration
5. **Containerisation** - Configuration Docker complète
6. **Performances** - Indices appropriés sur les tables

---

## Pertinence de la Dockerisation

Le projet **SenStade** utilise la **containerisation via Docker et Docker Compose** pour plusieurs raisons stratégiques et techniques :

### 1. **Reproductibilité de l'Environnement**
Docker garantit que l'application s'exécute de manière identique, indépendamment de la machine hôte. Cela élimine les problèmes du type "ça marche chez moi mais pas chez vous". Chaque conteneur contient :
- L'OS de base
- Python 3.10+ avec toutes les dépendances
- MySQL 8.0 préconfigurée
- Nginx avec sa configuration SSL/TLS
- Les fichiers de l'application

**Avantage** : Les développeurs et les administrateurs système travaillent dans le même environnement.

### 2. **Isolation et Sécurité**
Chaque service (API, BD, Reverse Proxy) s'exécute dans son propre conteneur isolé :
- La base de données ne peut pas être directement accessible de l'extérieur
- L'API s'exécute avec les permissions minimales nécessaires
- Nginx agit comme couche de sécurité supplémentaire (reverse proxy SSL/TLS)
- Les logs et données sont séparés des conteneurs

**Avantage** : Amélioration drastique de la surface d'attaque et limitation des risques de sécurité.

### 3. **Scalabilité et Déploiement**
Avec Docker Compose, il est possible de :
- Déployer l'application complète avec une seule commande : `docker-compose up`
- Scaler horizontalement en créant plusieurs instances de l'API
- Mettre à jour les services sans arrêter l'application (blue-green deployment)
- Passer rapidement du développement local à la production

**Avantage** : Réduction massive du temps de déploiement et meilleure gestion des versions.

### 4. **Gestion des Dépendances**
Les Dockerfiles définissent précisément les dépendances du projet :
- **requirements.txt** pour Python
- Versions spécifiques de MySQL, Nginx, Ubuntu

Cela évite les conflits de versions et les dépendances système manquantes.

**Avantage** : Plus de problèmes d'installation manuelle ou de versions incompatibles.

### 5. **Facilité de Développement**
Les développeurs n'ont pas besoin d'installer localement :
- Python 3.10+
- MySQL 8.0
- Nginx
- Les bibliothèques système

Une seule commande lance le stack complet avec `docker-compose up`.

**Avantage** : Onboarding rapide des nouveaux développeurs, moins de configurations locales différentes.

### 6. **Persistance des Données et Sauvegardes**
Docker Compose permet de gérer des **volumes persistants** :
- Les données MySQL sont sauvegardées dans `/backups/`
- Les logs sont accessibles via les volumes montés
- Les uploads (images, QR codes) sont persistants

**Avantage** : Données sauvegardées même si le conteneur est arrêté.

### 7. **Orchestration Multi-Services**
Docker Compose ajoute le feature networking automatique :
- L'API communique avec MySQL via le hostname `db`
- Nginx agit comme reverse proxy vers l'API
- Tous les conteneurs sont sur le même réseau Docker

**Avantage** : Configuration réseau simplifiée et plus maintenable.

### 8. **Conformité avec les Standards Cloud**
Les containers Docker sont le standard de facto pour :
- **Kubernetes** (orchestration en cloud)
- **AWS ECR** (registre d'images)
- **Azure Container Instances**
- **Google Cloud Run**

Cela rend l'application portable vers n'importe quelle plateforme cloud.

**Avantage** : Application prête pour une scalabilité cloud future.

### 9. **Versioning et CI/CD**
Les images Docker peuvent être versionnées et stockées dans un registre :
- Tag des images : `senstade:prod`, `senstade:dev`, `senstade:v1.0`
- Intégration facile avec CI/CD (GitHub Actions, GitLab CI, Jenkins)
- Rollback rapide en cas de problème

**Avantage** : Pipeline de déploiement automatisé et sûr.

### Conclusion sur Docker

**La dockerisation de SenStade n'est pas un luxe mais une nécessité** pour :
✅ Assurer la qualité et la reproductibilité
✅ Renforcer la sécurité
✅ Faciliter le déploiement et la maintenance
✅ Permettre la scalabilité
✅ Préparer une évolution vers le cloud

---

## Perspectives Futures

- 🔄 Connecteurs de paiement supplémentaires (Stripe, Paypal)
- 📱 Application mobile (React Native/Flutter)
- 🗺️ Géolocalisation des terrains
- 📊 Dashboard analytique avancé
- 🔔 Notification en temps réel (WebSocket)
- 🤖 IA pour recommandations (ML)
- 📅 Calendrier interactif
- 💬 Chat en temps réel support

---

## Conclusion

Le projet **SenStade** est une plateforme de réservation de terrain de football complète et fonctionnelle, développée selon les principes de la **Programmation Orientée Objet**.

### Objectifs Atteints

✅ Système de réservation de terrains en ligne
✅ Gestion complète des paiements
✅ Système de feedback utilisateurs
✅ Interface administrative pour les gestionnaires
✅ Authentification sécurisée
✅ Modèle de données relationnel bien structuré
✅ Déploiement containerisé (Docker)
✅ API REST bien documentée

### Technologies Modernes

Le projet utilise un **stack technologique moderne et robuste** :
- **Backend** : FastAPI (Framework Python haute performance)
- **BD** : MySQL (Système relationnel éprouvé)
- **Infrastructure** : Docker & Nginx
- **Sécurité** : JWT + bcrypt + HTTPS

### Qualité du Code

L'architecture respecte les **bonnes pratiques de POO** :
- Séparation des responsabilités (Modèles, Services, Routes)
- Réutilisabilité du code
- Maintenabilité et extensibilité
- Documentation complète

---

---

## Guide de Démarrage et Installation

Ce guide fournit des instructions détaillées pour installer, configurer et exécuter la plateforme **SenStade** sur votre machine locale ou en production.

### Prérequis Système

Avant de commencer, assurez-vous que les éléments suivants sont installés sur votre système :

#### Windows / macOS / Linux
- **Docker** (version 20.10+) : [Télécharger Docker](https://www.docker.com/products/docker-desktop/)
- **Docker Compose** (version 1.29+) : généralement fourni avec Docker Desktop
- **Git** (pour cloner le repository)
- **Make** (optionnel, pour utiliser le Makefile)

#### Vérification des Installations
```bash
# Vérifier Docker
docker --version

# Vérifier Docker Compose
docker-compose --version

# Vérifier Git
git --version
```

### Structure des Fichiers de Configuration

Le projet contient des fichiers essentiels pour la containerisation :

| Fichier | Description |
|---------|-------------|
| `Dockerfile` | Définition de l'image Docker pour l'application |
| `docker-compose.yml` | Orchestration des services (API, MySQL, Nginx) |
| `Makefile` | Raccourcis pour les commandes Docker courantes |
| `requirements.txt` | Dépendances Python (FastAPI, SQLAlchemy, etc.) |
| `nginx.conf` | Configuration du serveur web Nginx (reverse proxy) |
| `.env` | Variables d'environnement (optionnel) |

### Étapes d'Installation

#### 1. Cloner le Dépôt
```bash
# Cloner le projet depuis le dépôt
git clone <URL_DU_REPOSITORY> senstade
cd senstade
```

#### 2. Configuration des Variables d'Environnement
```bash
# Créer un fichier .env (optionnel)
cat > .env << EOF
# Configuration MySQL
MYSQL_ROOT_PASSWORD=senstade_root_2026
MYSQL_DATABASE=senstade_db
MYSQL_USER=senstade_user
MYSQL_PASSWORD=senstade_pass_2026

# Configuration API
API_PORT=8000
FASTAPI_ENV=production

# Configuration Nginx
NGINX_PORT=2026
SSL_CERT_PATH=/etc/nginx/certs
EOF
```

#### 3. Construire les Images Docker

**Avec Make (recommandé)** :
```bash
make build
```

**Ou directement avec Docker Compose** :
```bash
docker-compose build
```

Cette commande :
- Télécharge l'image de base Ubuntu
- Installe Python 3.10 et les dépendances
- Copie les fichiers de l'application
- Prépare les conteneurs MySQL et Nginx

#### 4. Démarrer les Services

**Avec Make** :
```bash
make up
```

**Ou avec Docker Compose** :
```bash
docker-compose up -d
```

Les services démarrés :
- **db** : Conteneur MySQL sur le port 3306 (interne)
- **api** : API FastAPI sur le port 8000 (interne)
- **nginx** : Nginx sur le port 2026 (accès externe)

#### 5. Attendre la Disponibilité de la BD

Après le démarrage, attendez ~30 secondes pour que MySQL soit complètement initialisé :
```bash
# Vérifier l'état des conteneurs
docker-compose ps

# Consulter les logs d'initialisation
make logs
```

#### 6. Initialiser la Base de Données

```bash
# Exécuter les scripts d'initialisation
docker-compose exec db mysql -uroot -psenstade_root_2026 < Database/init.sql

# Vérifier les migrations (optionnel)
docker-compose exec db mysql -uroot -psenstade_root_2026 < Database/migrate_users_table.sql
```

### Accès à l'Application

Une fois démarrée, l'application est accessible à ces adresses :

| Service | URL | Description |
|---------|-----|-----------|
| **Frontend** | https://localhost:2026 | Interface utilisateur principale |
| **Admin** | https://localhost:2026/admin.html | Panneau administrateur |
| **API REST** | https://localhost:2026/api/v1 | Endpoints API (JSON) |

**Note** : Les certificats SSL auto-signés peuvent générer un avertissement. C'est normal en développement.

### Commandes Courantes

#### Gestion des Conteneurs
```bash
# Démarrer les services
make up
# ou
docker-compose up -d

# Arrêter les services
make down
# ou
docker-compose down

# Redémarrer les services
make restart
# ou
docker-compose restart

# Voir l'état
docker-compose ps
```

#### Visualisation des Logs
```bash
# Tous les logs
make logs
# ou
docker-compose logs -f

# Logs de l'API uniquement
docker-compose logs -f api

# Logs de MySQL uniquement
docker-compose logs -f db

# Logs de Nginx
docker-compose logs -f nginx
```

#### Accès à la Base de Données
```bash
# Se connecter à MySQL
docker-compose exec db mysql -usenstade_user -psenstade_pass_2026 -D senstade_db

# Exécuter une requête SQL
docker-compose exec db mysql -usenstade_user -psenstade_pass_2026 -D senstade_db -e "SELECT VERSION();"
```

#### Accès au Shell du Conteneur API
```bash
# Ouvrir un shell Python dans le conteneur
docker-compose exec api /bin/bash

# Tester l'API localement
docker-compose exec api python -c "import fastapi; print(fastapi.__version__)"
```

### Sauvegardes et Restauration

#### Backup de la Base de Données
```bash
# Créer une sauvegarde
docker-compose exec db mysqldump -uroot -psenstade_root_2026 senstade_db > backups/backup_$(date +%Y%m%d_%H%M%S).sql
```

#### Restauration depuis une Sauvegarde
```bash
# Restaurer une sauvegarde
docker-compose exec db mysql -uroot -psenstade_root_2026 senstade_db < backups/db_backup_20260226_123751.sql
```

### Troubleshooting et Dépannage

#### Port déjà utilisé
```bash
# Si le port 2026 est occupé, modifiez docker-compose.yml
# ports:
#   - "3027:80"  # Utiliser 3027 à la place
```

#### Conteneur qui refuse de démarrer
```bash
# Vérifier les logs détaillés
docker-compose logs api

# Rebuild complèt (sans cache)
docker-compose build --no-cache
```

#### Problèmes de permissions
```bash
# Sur Linux, utiliser sudo si nécessaire
sudo docker-compose up

# Ou ajouter l'utilisateur au groupe docker
sudo usermod -aG docker $USER
newgrp docker
```

#### MySQL n'initialise pas
```bash
# Vérifier les logs MySQL
docker-compose logs db

# Supprimer les volumes et recommencer
docker-compose down -v
docker-compose up
```

### Configuration Avancée

#### Modification des Variables d'Environnement

Éditez `docker-compose.yml` pour modifier :

```yaml
environment:
  - MYSQL_ROOT_PASSWORD=votre_password
  - MYSQL_DATABASE=senstade_db
  - MYSQL_USER=utilisateur
  - MYSQL_PASSWORD=password
```

#### Augmenter les Ressources

Pour les machines puissantes, modifier `docker-compose.yml` :

```yaml
services:
  api:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
```

#### Désactiver le SSL (développement)

Dans `nginx.conf`, commentez les lignes SSL et écoutez sur le port 80 :

```nginx
# listen 443 ssl http2;
# ssl_certificate /etc/nginx/certs/cert.pem;
# ssl_certificate_key /etc/nginx/certs/key.pem;
listen 80;
```

### Vérification de Santé

Après le démarrage, vérifiez que tout fonctionne :

```bash
# Vérifier l'API
curl https://localhost:2026/api/v1/health

# Ping MySQL
docker-compose exec db ping -c 1 127.0.0.1

# Vérifier Nginx
docker-compose exec nginx curl -I http://localhost
```

### Production vs Développement

#### Mode Développement
```bash
# Garder les logs actifs
docker-compose up
```

#### Mode Production
```bash
# Lancer en arrière-plan
docker-compose up -d

# Configurer les alertes et monitoring
# Ajouter des certificats SSL valides
# Mettre en place une stratégie de backups
```

---

## Auteurs

**Groupe 3 - SRIV Master 1**  
Université Numérique Cheikh Hamidou Kane

| Nom | Email |
|-----|-------|
| Sidy DIAGNE | sidy.diagne@unchk.edu.sn |
| Seckou DIEBATE | seckou.diebate@unchk.edu.sn |
| Modou DIOUF | modou.diouf14@unchk.edu.sn |
| Dome FAYE | dome.faye@unchk.edu.sn |
| Coumba NGOM | coumba.ngom3@unchk.edu.sn |
| Ibrahima Khalil SECK | ibrahimakhalil.seck@unchk.edu.sn |

---

**Document téminé** : 19 février 2026  
**Version** : 1.0  
**Statut** : Final
