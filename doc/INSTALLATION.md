# 🚀 Guide d'Installation - SenStade

## Pour le Professeur

Ce guide explique comment récupérer le projet tel qu'il a été soumis avec **toutes les données d'exemple**.

### ✅ Prérequis
- Docker Desktop (https://www.docker.com/)
- Git

### 📥 Installation Rapide

#### 1. Cloner le projet
```bash
git clone <URL_DU_REPOSITORY>
cd terrainFootReservation_projet_g3_poo_unchk_DOCKERISED
```

#### 2. Construire et lancer
```bash
docker-compose build
docker-compose up -d
```

#### 3. Charger les données d'exemple
```bash
# Utiliser le script d'importation automatique
bash import_data.sh

# OU manuellement:
# Attendre ~30 secondes pour que MySQL démarre
sleep 30

# Charger les données
docker-compose exec -T mysql mysql -uroot -psenstade_root_2026 senstade_db < Database/senstade_data_complete.sql
```

#### 4. Accéder à l'application
- **Frontend** : https://localhost:2026
- **Admin** : https://localhost:2026/admin.html
- **API** : https://localhost:2026/api/v1

### 📝 Comptes de Test

Pour se connecter et tester l'application, consultez le fichier **[COMPTES_DE_TEST.md](COMPTES_DE_TEST.md)**

Ce fichier contient:
- ✅ 6 comptes admin avec différents rôles
- ✅ Plusieurs comptes utilisateurs simples
- ✅ Mots de passe de test
- ✅ Scénarios de test recommandés
- ✅ Permissions et accès par rôle

### 🛑 Arrêter le projet
```bash
docker-compose down
```

### ⚠️ Problèmes Courants

**Le port 2026 est déjà utilisé :**
```bash
# Modifier docker-compose.yml et utiliser un autre port
# ports:
#   - "3027:80"
```

**MySQL ne démarre pas :**
```bash
docker-compose logs db
# Puis reconstruire sans cache
docker-compose build --no-cache
docker-compose up
```

**Images non chargées :**
Les images de terrain et QR codes sont inclus

---

**Groupe 3 - SRIV Master 1**  
UNIVERSITÉ NUMÉRIQUE CHEIKH HAMIDOU KANE
