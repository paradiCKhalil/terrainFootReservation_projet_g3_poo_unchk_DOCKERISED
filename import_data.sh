#!/bin/bash
# Script d'importation des données pour le professeur
# Ce script charge les données d'exemple dans la base de données

echo "⏳ Attente du démarrage de MySQL (30 secondes)..."
sleep 30

echo ""
echo "📊 Importation des données d'exemple..."

docker-compose exec -T mysql mysql \
  -uroot \
  -psenstade_root_2026 \
  senstade_db < Database/senstade_data_complete.sql 2>/dev/null

if [ $? -eq 0 ]; then
  echo "✅ Importation réussie!"
  echo ""
  echo "📝 Les données suivantes ont été importées:"
  echo "   • Tables de données"
  echo "   • Utilisateurs exemple"
  echo "   • Terrains de football"
  echo "   • Réservations"
  echo "   • Paiements"
  echo "   • Feedbacks"
  echo "   • Billets et matchs"
  echo ""
  echo "✨ Le projet est prêt avec les mêmes données que le groupe!"
else
  echo "❌ Erreur lors de l'importation"
  exit 1
fi
