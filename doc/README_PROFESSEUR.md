# 🏀 SenStade - Plateforme de Réservation de Terrain de Football

## 📖 Bienvenue Professeur!

Merci d'avoir téléchargé le projet **SenStade** du **Groupe 3** (Master 1 SRIV - UNCHK).

Ce README vous guidera pour mettre en place le projet rapidement avec **toutes les données d'exemple du groupe**.

---

## 🚀 Démarrage Rapide (3 étapes)

### 1️⃣ Installer Docker

Téléchargez et installez **Docker Desktop**:  
https://www.docker.com/products/docker-desktop/

### 2️⃣ Lancer le Projet

```bash
# Construire les images
docker-compose build

# Démarrer les services
docker-compose up -d

# Charger les données d'exemple (optionnel, très recommandé!)
bash import_data.sh
```

### 3️⃣ Accéder à l'Application

- **Frontend** : https://localhost:2026
- **Admin** : https://localhost:2026/admin.html
- **API** : https://localhost:2026/api/v1

---

## 📚 Documentation Essentielle

### Pour Comprendre le Projet
📄 **[RAPPORT_DE-PROJET-GROUP3-RESERVATION-TERRAIN-DE-FOOTBAL.md](RAPPORT_DE-PROJET-GROUP3-RESERVATION-TERRAIN-DE-FOOTBAL.md)**
- Architecture complète
- Modèle de données
- Technologies utilisées
- Guide d'installation détaillé

### Pour S'identifier et Tester
👤 **[COMPTES_DE_TEST.md](COMPTES_DE_TEST.md)** ⭐ **À LIRE EN PRIORITÉ**
- 6 comptes **Administrator** avec différents rôles
- Plusieurs comptes **Utilisateurs simples**
- Mots de passe de test
- Scénarios de test recommandés

### Pour Installer le Projet
📦 **[INSTALLATION.md](INSTALLATION.md)**
- Prérequis système
- Installation pas à pas
- Dépannage des problèmes courants

### Pour Soumettre à d'Autres
📝 **[SOUMETTRE_AU_PROFESSEUR.md](SOUMETTRE_AU_PROFESSEUR.md)**
- Guide pour partager le projet
- Checklist avant soumission
- Comment reproduire le projet

### Pour Comprendre les Données
📊 **[donnees.md](donnees.md)**
- Contenu des données exportées
- Comment regénérer les données
- Format du fichier SQL

---

## 🔐 Comptes de Test Rapides

### 👨‍💼 Admin (Accès Complet)

| Identifiant | Mot de passe |
|-------------|----------------|
| **ibrahimakhalil313** | `admin123` |

📧 Email: ibrahimakhalil.seck@unchk.edu.sn  
Accès: https://localhost:2026/admin.html

### 👤 Utilisateur Simple

| Identifiant | Mot de passe |
|-------------|----------------|
| **testuser** | `user123` |

📧 Email: test@example.com  
Accès: https://localhost:2026

### 👥 Autres Admins Disponibles
- **sidy619** (Admin Réservations)
- **dome234** (Admin Terrains)
- **coumba228** (Admin Billets)
- ... et 10+ autres comptes utilisateurs

**Pour la liste complète:** Voir [COMPTES_DE_TEST.md](COMPTES_DE_TEST.md)

---

## 📊 Contenu des Données

Le projet inclut un export **complet** de la base de données avec:

| Élément | Quantité |
|---------|----------|
| **Utilisateurs** | 20+ (admins + users) |
| **Terrains** | 5+ stades de football |
| **Matchs** | Plusieurs matchs programmés |
| **Réservations** | Exemples de réservations |
| **Paiements** | Transactions complètes |
| **Feedbacks** | Avis et évaluations |
| **Billets** | Avec codes QR générés |

**Fichier:** `Database/senstade_data_complete.sql` (67 KB)

---

## 💻 Structure du Projet

```
terrainFootReservation_projet_g3_poo_unchk_DOCKERISED/
├── 📁 App/                          (Code source)
│   ├── 📁 front/                    (Interfaces HTML)
│   ├── 📁 services/                 (Logique métier)
│   └── 📁 www/                      (Routes API)
│
├── 🐳 Docker & Infrastructure
│   ├── docker-compose.yml           (Orchestration)
│   ├── Dockerfile                   (Image API)
│   ├── nginx.conf                   (Reverse proxy)
│   └── requirements.txt             (Dépendances Python)
│
├── 💾 Base de Données
│   ├── init.sql                     (Structure initiale)
│   ├── senstade_data_complete.sql   (Données avec exemples)
│   └── README_DONNEES.md            (Guide des données)
│
└── 📖 Documentation
    ├── RAPPORT_DE-PROJET-...md      (Rapport complet)
    ├── COMPTES_DE_TEST.md           (Identifiants)
    ├── INSTALLATION.md              (Guide installation)
    └── SOUMETTRE_AU_PROFESSEUR.md   (Guide soumission)
```

---

## 🎯 Cas d'Usage de Test

### Scénario 1: Créer une Réservation
1. Connectez-vous comme **testuser / user123**
2. Sélectionnez un terrain
3. Choisissez une date/heure
4. Réservez et pagez

### Scénario 2: Valider une Réservation (Admin)
1. Connectez-vous comme **ibrahimakhalil313 / Senstade.2026**
2. Allez à https://localhost:2026/admin.html
3. Voyez les réservations en attente
4. Validez une réservation

### Scénario 3: Vendre des Billets de Match
1. Connectez-vous comme **coumba228 / Sebstade@unchk206**
2. Créez un match
3. Définissez les billets et tarifs
4. Voyez les ventes

---

## 🔧 Le projet s'arrête?

### Vérifier l'état
```bash
docker-compose ps
```

### Redémarrer
```bash
docker-compose restart
```

### voir les logs
```bash
docker-compose logs -f
```

### Réinitialiser complètement
```bash
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d
bash import_data.sh
```

---

## ✨ Informations du Groupe

**Groupe 3 - Master 1 SRIV**  
UNIVERSITÉ NUMÉRIQUE CHEIKH HAMIDOU KANE

### Membres
- ✅ Sidy DIAGNE
- ✅ Seckou DIEBATE
- ✅ Modou DIOUF
- ✅ Dome FAYE
- ✅ Coumba NGOM
- ✅ Ibrahima Khalil SECK

### Module
POO (Programmation Orientée Objet)

### Date
1er mars 2026

---

## 🌟 Points Forts du Projet

✅ **Architecture POO** bien structurée (Modèles, Services, Routes)  
✅ **Base de données** MySQL avec 9 tables relationnelles  
✅ **API REST** FastAPI complète avec 30+ endpoints  
✅ **Authentification** sécurisée (JWT + bcrypt)  
✅ **Dockerisé** pour déploiement facile et reproductible  
✅ **Données d'exemple** complètes pour tester immédiatement  
✅ **Interface responsive** HTML/CSS/JavaScript  
✅ **Rôles admin** avec différentes permissions  

---

## 📞 Support

Si vous avez besoin de plus d'informations:

1. **Pour l'installation**: Consultez [INSTALLATION.md](INSTALLATION.md)
2. **Pour les comptes**: Consultez [COMPTES_DE_TEST.md](COMPTES_DE_TEST.md)  
3. **Pour l'architecture**: Consultez le [rapport complet](RAPPORT_DE-PROJET-GROUP3-RESERVATION-TERRAIN-DE-FOOTBAL.md)
4. **Pour regénérer les données**: Lisez [donnees.md](donnees.md)

---

## ✅ Prochaines Étapes

1. ✅ Installer Docker Desktop
2. ✅ Lancer `docker-compose up -d`
3. ✅ Exécuter `bash import_data.sh`
4. ✅ Ouvrir https://localhost:2026
5. ✅ Se connecter avec les comptes de test
6. ✅ Explorer l'application!

---

**Merci d'avoir consulté SenStade! 🎉**

_Groupe 3 - SRIV Master 1 UNCHK_
