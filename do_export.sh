#!/bin/bash
# Export les données de la BD pour le professeur

docker exec senstade_mysql mysqldump \
  -usenstade_2dc9ce0410f4bc5b \
  -p'T,*ujEi%Dm&h:!j(bmj)FNFd*8*oEz{g7_AXNn.CUPd4)2NsOA@b' \
  senstade_ce0acb2d11115a99 2>/dev/null > Database/senstade_data_complete.sql

if [ $? -eq 0 ]; then
  echo "✅ Export réussi"
  wc -l Database/senstade_data_complete.sql
else
  echo "❌ Erreur d'export"
  exit 1
fi
