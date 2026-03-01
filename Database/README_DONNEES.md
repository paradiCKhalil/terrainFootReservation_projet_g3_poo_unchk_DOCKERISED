# 📊 Données d'Exemple - Groupe 3

## ℹ️ À propos de ce dossier

Ce dossier contient les **données complètes de la projet SenStade** telles qu'elles ont été développées et testées par le **Groupe 3**.

### Fichiers Importants

| Fichier | Description |
|---------|-------------|
| `init.sql` | Script d'initialisation des tables (structure) |
| `migrate_users_table.sql` | Migration optionnelle des colonnes utilisateur |
| `senstade_data_complete.sql` | **Export COMPLET des données (66 KB)** - À utiliser pour avoir les mêmes données que le groupe |

## 🚀 Comment utiliser les données

### Option 1: Script automatique (Recommandé)

Après avoir lancé les conteneurs avec `docker-compose up`:

```bash
bash import_data.sh
```

Ce script va:
1. ⏳ Attendre 30 secondes pour que MySQL démarre
2. 📥 Charger automatiquement le fichier `senstade_data_complete.sql`
3. ✅ Afficher un message de confirmation

### Option 2: Commande manuelle

```bash
# Attendre que MySQL soit prêt
sleep 30

# Charger les données (avec docker-compose)
docker-compose exec -T mysql mysql -uroot -psenstade_root_2026 senstade_db < Database/senstade_data_complete.sql

# Ou directement (si connecté au conteneur)
docker exec senstade_mysql mysql -uroot -psenstade_root_2026 senstade_db < /path/to/senstade_data_complete.sql
```

## 📋 Contenu des données

Le fichier `senstade_data_complete.sql` contient:

| Élément | Quantité | Détails |
|---------|----------|---------|
| **Tables** | 9 | Billeteries, Billets, Equipes, Feedbacks, Matchs, Paiements, Terrains, Terrain_Reservations, Users |
| **Utilisateurs** | Plusieurs | Compte admin et comptes utilisateurs de test |
| **Terrains** | Plusieurs | Stades avec descriptions et tarifs |
| **Matchs** | Plusieurs | Matchs de football avec horaires |
| **Réservations** | Plusieurs | Réservations de terrains avec différents statuts |
| **Paiements** | Plusieurs | Transactions complètes avec statuts |
| **Feedbacks** | Plusieurs | Évaluations et commentaires des utilisateurs |
| **Billets** | Plusieurs | Billets de match avec codes QR |

## ⚠️ Important

- Le fichier `senstade_data_complete.sql` doit être **commité dans Git** pour que le professeur ait exactement les mêmes données
- Si vous modifiez les données, vous pouvez régénérer ce fichier avec:
  ```bash
  bash do_export.sh
  ```

## 🔐 Données Sensibles

Les données contiennent:
- ✅ Mots de passe hashés (sécurisé)
- ✅ Tokens JWT (à usage interne)
- ✅ Tokens de paiement (pour tests uniquement)

**Ces données ne doivent être utilisées que pour le développement et les tests.**

## 📞 Support

Pour plus d'informations sur les utilisateurs et les données de test, consultez:
- [RAPPORT_DE-PROJET-GROUP3-RESERVATION-TERRAIN-DE-FOOTBAL.md](../RAPPORT_DE-PROJET-GROUP3-RESERVATION-TERRAIN-DE-FOOTBAL.md)
- [INSTALLATION.md](../INSTALLATION.md)

---

**Groupe 3 - SRIV Master 1**  
UNIVERSITÉ NUMÉRIQUE CHEIKH HAMIDOU KANE  
Date: 1er mars 2026
