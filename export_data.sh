#!/bin/bash

# Script d'export des données pour le professeur
# Ce script exporte toutes les données de la base de données MySQL

CONTAINER_NAME="senstade_mysql"
DB_USER="senstade_2dc9ce0410f4bc5b"
DB_PASSWORD='T,*ujEi%Dm&h:!j(bmj)FNFd*8*oEz{g7_AXNn.CUPd4)2NsOA@b'
DB_NAME="senstade_ce0acb2d11115a99"
OUTPUT_FILE="Database/senstade_data_complete.sql"

echo "📊 Début de l'export des données..."
echo "Container: $CONTAINER_NAME"
echo "Base de données: $DB_NAME"
echo "Fichier de sortie: $OUTPUT_FILE"

docker exec $CONTAINER_NAME mysqldump -u"$DB_USER" -p"$DB_PASSWORD" "$DB_NAME" 2>/dev/null > "$OUTPUT_FILE"

if [ $? -eq 0 ]; then
    LINES=$(wc -l < "$OUTPUT_FILE")
    SIZE=$(du -h "$OUTPUT_FILE" | cut -f1)
    echo "✅ Export réussi!"
    echo "📄 Fichier créé: $OUTPUT_FILE"
    echo "📊 Taille: $SIZE"
    echo "📈 Nombre de lignes: $LINES"
else
    echo "❌ Erreur lors de l'export"
    exit 1
fi
