# 👤 Comptes de Test - SenStade

## 🔑 Informations d'Accès

Les comptes suivants sont disponibles pour tester l'application. Tous les mots de passe par défaut sont en clair ci-dessous.

---

## 👨‍💼 Comptes ADMIN

### 1. ADMIN COMPLET (Accès Total)

| Propriété | Valeur |
|-----------|--------|
| **Nom Complet** | Ibrahima Khalil SECK |
| **Email** | ibrahimakhalil.seck@unchk.edu.sn |
| **Nom d'utilisateur** | ibrahimakhalil313 |
| **Mot de passe** | `Senstade.2026` |
| **Rôle** | `ADMIN_FULL` |
| **Permissions** | ✅ Gestion complète (réservations, terrains, billets, paiements) |

**Accès:** https://localhost:2026/admin.html

---

### 2. Admin Réservations 1

| Propriété | Valeur |
|-----------|--------|
| **Nom Complet** | Sidy DIAGNE |
| **Email** | sidy.diagne@unchk.edu.sn |
| **Nom d'utilisateur** | sidy619 |
| **Mot de passe** | `Senstade@unchk206` |
| **Rôle** | `ADMIN_RESERVATIONS` |
| **Permissions** | ✅ Gestion des réservations et paiements |

---

### 3. Admin Réservations 2

| Propriété | Valeur |
|-----------|--------|
| **Nom Complet** | Modou DIOUF |
| **Email** | modou.diouf14@unchk.edu.sn |
| **Nom d'utilisateur** | modou541 |
| **Mot de passe** | `Senstade@unchk206` |
| **Rôle** | `ADMIN_RESERVATIONS` |
| **Permissions** | ✅ Gestion des réservations et paiements |

---

### 4. Admin Terrains

| Propriété | Valeur |
|-----------|--------|
| **Nom Complet** | Dome FAYE |
| **Email** | dome.faye@unchk.edu.sn |
| **Nom d'utilisateur** | dome234 |
| **Mot de passe** | `Senstade@unchk206` |
| **Rôle** | `ADMIN_TERRAINS` |
| **Permissions** | ✅ Gestion des terrains et leurs descriptions |

---

### 6. Admin Billets

| Propriété | Valeur |
|-----------|--------|
| **Nom Complet** | Coumba NGOM |
| **Email** | coumba.ngom3@unchk.edu.sn |
| **Nom d'utilisateur** | coumba228 |
| **Mot de passe** | `Senstade@unchk206` |
| **Rôle** | `ADMIN_BILLETS` |
| **Permissions** | ✅ Gestion des matchs et billets |

---

## 👥 Comptes Utilisateurs Simples

### Utilisateur de Test Standard

| Propriété | Valeur |
|-----------|--------|
| **Nom Complet** | Seckou DIEBATE |
| **Email** | seckou.diebate@unchk.edu.sn |
| **Nom d'utilisateur** | seckou634 |
| **Mot de passe** | `Senstade@unchk206` |
| **Rôle** | `USER` |
| **Permissions** | ✅ Réserver des terrains, faire des paiements, laisser des feedbacks |

**Accès:** https://localhost:2026

---

### Autres Utilisateurs Simples

Plusieurs autres comptes utilisateurs sont disponibles pour tester en tant que client:

| Email | Nom d'utilisateur | Nom Complet | Mot de passe |
|-------|-------------------|-------------|-------------|
| elmakhtar.diop@unchk.edu.sn | elmakhtar001 | El Makhtar DIOP | `Senstade@unchk206` |
| cheikhahmadoubamba.fall1@unchk.edu.sn | cheikhahmadoubamba466 | Cheikh Ahmadou Bamba FALL | `Senstade@unchk206` |
| anta.gaye3@unchk.edu.sn | anta772 | Anta GAYE | `Senstade@unchk206` |
| abdou.kebe@unchk.edu.sn | abdou972 | Abdou KEBE | `Senstade@unchk206` |
| mouhamadoumoustapha.sall2@unchk.edu.sn | mouhamadoumoustapha900 | Mouhamadou Moustapha SALL | `Senstade@unchk206` |
| tening.dieng@unchk.edu.sn | tening804 | Tening DIENG | `Senstade@unchk206` |
| saliou.faye15@unchk.edu.sn | saliou383 | Saliou FAYE | `Senstade@unchk206` |
| Omaroo@unchk.edu.sn | omar382 | Omaroo GUINDO | `Senstade@unchk206` |
| khadyditesophie.ndiaye@unchk.edu.sn | khadyditesophie902 | Khady Dite Sophie NDIAYE | `Senstade@unchk206` |

---

## 🧪 Scénarios de Test Recommandés

### Test 1: Créer une Réservation (Utilisateur Simple)
```
1. Se connecter avec: seckou634 / Senstade@unchk206
2. Aller à https://localhost:2026
3. Sélectionner un terrain
4. Choisir une date et heure
5. Effectuer la réservation
```

### Test 2: Valider une Réservation (Admin Réservations)
```
1. Se connecter avec: sidy619 / Senstade@unchk206
2. Aller à https://localhost:2026/admin.html
3. Voir les réservations en attente
4. Valider une réservation
```

### Test 3: Gérer les Terrains (Admin Terrains)
```
1. Se connecter avec: dome234 / Senstade@unchk206
2. Aller à https://localhost:2026/admin.html
3. Ajouter/Modifier/Supprimer des terrains
```

### Test 4: Gérer les Billets de Match (Admin Billets)
```
1. Se connecter avec: coumba228 / Senstade@unchk206
2. Aller à https://localhost:2026/admin.html
3. Créer un match
4. Définir les tarifs de billets
5. Voir les ventes de billets
```

### Test 5: Accès Complet (Admin Full)
```
1. Se connecter avec: ibrahimakhalil313 / Senstade.2026
2. Accès à toutes les fonctionnalités administrateur
3. Voir tous les rapports et statistiques
```

---

## 🔐 Sécurité

⚠️ **IMPORTANT:**
- Ces mots de passe sont pour le **développement et les tests uniquement**
- En production, utilisez des mots de passe forts et uniques
- Les mots de passe sont stockés en base de données en format hashé (bcrypt)
- Ne jamais partager ces identifiants en public

---

## 📊 Rôles et Permissions

### USER (Utilisateur Standard)
- ✅ Consulter les terrains
- ✅ Réserver un terrain
- ✅ Payer une réservation
- ✅ Laisser un feedback
- ✅ Consulter son profil

### ADMIN_RESERVATIONS
- ✅ Voir toutes les réservations
- ✅ Valider/Annuler les réservations
- ✅ Voir les paiements
- ✅ Générer des rapports de réservation

### ADMIN_TERRAINS
- ✅ Ajouter/Modifier/Supprimer des terrains
- ✅ Gérer les tarifs
- ✅ Voir l'historique des terrains

### ADMIN_BILLETS
- ✅ Créer/Modifier/Supprimer les matchs
- ✅ Gérer les billeteries
- ✅ Voir les ventes de billets
- ✅ Générer les codes QR

### ADMIN_FULL
- ✅ **Accès complet à tout**
- ✅ Gestion des utilisateurs
- ✅ Gestion des terrains
- ✅ Gestion des réservations
- ✅ Gestion des billets
- ✅ Gestion des paiements
- ✅ Rapports et statistiques

---

## 🔗 Accès à l'Application

| Page | URL | Utilisateur |
|------|-----|-------------|
| **Accueil** | https://localhost:2026 | Tous |
| **Connexion** | https://localhost:2026/login | Tous |
| **Admin** | https://localhost:2026/admin.html | Admin uniquement |
| **API** | https://localhost:2026/api/v1 | API requests |

---

## 💾 Ajouter de Nouveaux Utilisateurs

Pour ajouter d'autres comptes de test utilisez l'interface et creer un compte.

---

## 📝 Notes pour le Professeur

- Tous ces comptes sont inclus dans le fichier `senstade_data_complete.sql`
- Les mots de passe sont définis lors de l'import des données
- Vous ne pouvez pas modifier les mots de passe directement dans la base de données si nécessaire car ils sont crypté
- Pour réinitialiser, réexécutez: `bash import_data.sh`

---

**Groupe 3 - SRIV Master 1**  
UNIVERSITÉ NUMÉRIQUE CHEIKH HAMIDOU KANE  
Date: 21 Janvier 2026
