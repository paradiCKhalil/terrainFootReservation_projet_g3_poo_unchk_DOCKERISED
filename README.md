#  SenStade - Plateforme de Réservation de Terrain de Football

**Groupe 3 - Master 1 SRIV - UNIVERSITÉ NUMÉRIQUE CHEIKH HAMIDOU KANE**

Bienvenue sur SenStade! Une plateforme complète de réservation de terrain de football développée en **POO** avec **FastAPI** et **MySQL**.

---

## 📚 Documentation

### 👤 Pour Commencer (À lire en PRIORITÉ)
📖 **[doc/README_PROFESSEUR.md](doc/README_PROFESSEUR.md)**
- Vue d'ensemble du projet
- Comptes de test rapides
- Instructions de démarrage en 3 étapes

### 🔑 Pour S'identifier et Tester
👨‍💼 **[doc/COMPTES_DE_TEST.md](doc/COMPTES_DE_TEST.md)**
- 6 comptes **Admin** avec différents rôles
- 10+ comptes **Utilisateurs simples**
- Mot de passe de chaque compte
- Scénarios de test recommandés

### 📦 Pour Installer le Projet
🚀 **[doc/INSTALLATION.md](doc/INSTALLATION.md)**
- Prérequis système
- Installation pas à pas avec Docker
- Dépannage des problèmes courants
- Vérification de santé

### 📝 Pour Soumettre à d'Autres
📤 **[doc/SOUMETTRE_AU_PROFESSEUR.md](doc/SOUMETTRE_AU_PROFESSEUR.md)**
- Guide complet de soumission
- Checklist finale
- Fichiers clés à inclure
- Configuration Git

### 📊 Pour Comprendre l'Architecture
📄 **[doc/RAPPORT_DE-PROJET-GROUP3-RESERVATION-TERRAIN-DE-FOOTBAL.md](doc/RAPPORT_DE-PROJET-GROUP3-RESERVATION-TERRAIN-DE-FOOTBAL.md)**
- Cahier des charges
- Modèle de données relationnel
- Architecture en couches
- Sécurité et performances
- Pertinence de la Dockerisation
- Guide complet d'installation et démarrage

### 💾 Pour Comprendre les Données
📊 **[doc/donnees.md](doc/donnees.md)**
- Contenu des données exportées
- Comment regénérer les données
- Structure des fichiers SQL

---

## 🚀 Démarrage Rapide

```bash
# 1. Construire
docker-compose build

# 2. Lancer
docker-compose up -d

# 3. Charger les données (optionnel mais recommandé)
bash import_data.sh

# 4. Accéder (une fois Docker lancé)
# Frontend: https://localhost:2026
# Admin: https://localhost:2026/admin.html
# API: https://localhost:2026/api/v1
```

---

## 🔑 Comptes de Test Rapides

### Admin (Accès Complet)
```
Identifiant: ibrahimakhalil313
Mot de passe: Senstade.2026
Accès: https://localhost:2026/admin.html
```

### Utilisateur Simple
```
Identifiant: Seckou634
Mot de passe: Senstade@unchk206
Accès: https://localhost:2026
```

**Pour plus de comptes:** Voir [doc/COMPTES_DE_TEST.md](doc/COMPTES_DE_TEST.md)

---

## 📁 Structure du Projet

```
terrainFootReservation_projet_g3_poo_unchk_DOCKERISED/
├── 📁 doc/                     ← 📍 DOCUMENTATION COMPLÈTE
│   ├── README_PROFESSEUR.md          (Guide d'accueil)
│   ├── COMPTES_DE_TEST.md            (Identifiants)
│   ├── INSTALLATION.md               (Installation)
│   ├── SOUMETTRE_AU_PROFESSEUR.md    (Soumission)
│   ├── RAPPORT_DE-PROJET-...md       (Rapport technique)
│   └── donnees.md                    (Guide des données)
│
├── 📁 App/                      (Code source)
│   ├── 📁 front/                (Interfaces HTML)
│   ├── 📁 services/             (Logique métier)
│   └── 📁 www/                  (Routes API)
│
├── 📁 Database/                 (Base de données)
│   ├── init.sql
│   ├── senstade_data_complete.sql   (Données d'exemple - 67KB)
│   └── migrate_users_table.sql
│
├── 🐳 Docker & Configuration
│   ├── docker-compose.yml
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── requirements.txt
│   └── Makefile
│
├── 📄 Ce fichier (README.md)     ← Vous êtes ici
└── ... autres fichiers
```

---

## ✨ Caractéristiques Principales

✅ **Architecture POO** bien structurée (Modèles, Services, Routes)  
✅ **Base de données** MySQL avec 9 tables relationnelles  
✅ **API REST** FastAPI avec 30+ endpoints  
✅ **Authentification** JWT sécurisée avec bcrypt  
✅ **Dockerisé** pour déploiement facile et reproductible  
✅ **Données d'exemple** complètes prêtes à tester  
✅ **Interface responsive** avec HTML/CSS/JavaScript  
✅ **Rôles admin** multiples avec permissions granulaires  

---

## 👥 Groupe 3 - Membres

| Nom | Email |
|-----|-------|
| Sidy DIAGNE | sidy.diagne@unchk.edu.sn |
| Seckou DIEBATE | seckou.diebate@unchk.edu.sn |
| Modou DIOUF | modou.diouf14@unchk.edu.sn |
| Dome FAYE | dome.faye@unchk.edu.sn |
| Coumba NGOM | coumba.ngom3@unchk.edu.sn |
| Ibrahima Khalil SECK | ibrahimakhalil.seck@unchk.edu.sn |

**Module:** POO (Programmation Orientée Objet)  
**Formation:** Master 1 Système Réseau & Infrastructure Virtuelle (SRIV)  
**Université:** UNIVERSITÉ NUMÉRIQUE CHEIKH HAMIDOU KANE  
**Date:** 1er mars 2026

---

##  Besoin d'Aide?

1. **Démarrer le projet:** Voir [doc/README_PROFESSEUR.md](doc/README_PROFESSEUR.md)
2. **Problèmes d'installation:** Voir [doc/INSTALLATION.md](doc/INSTALLATION.md)
3. **Se connecter:** Voir [doc/COMPTES_DE_TEST.md](doc/COMPTES_DE_TEST.md)
4. **Architecture complète:** Voir [doc/RAPPORT_DE-PROJET-GROUP3-RESERVATION-TERRAIN-DE-FOOTBAL.md](doc/RAPPORT_DE-PROJET-GROUP3-RESERVATION-TERRAIN-DE-FOOTBAL.md)

---

## 🎯 Prochaines Étapes

1. ✅ Installer Docker Desktop
2. ✅ Lire [doc/README_PROFESSEUR.md](doc/README_PROFESSEUR.md)
3. ✅ Lancer `docker-compose up -d`
4. ✅ Exécuter `bash import_data.sh`
5. ✅ Ouvrir https://localhost:2026
6. ✅ Se connecter avec un compte de [doc/COMPTES_DE_TEST.md](doc/COMPTES_DE_TEST.md)
7. ✅ Explorer l'application!

---

**Merci d'avoir consulté SenStade! 🎉**

_Groupe 3 - Master 1 SRIV - UNCHK_
