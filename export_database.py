#!/usr/bin/env python3
"""
Script pour exporter les données de la base de données MySQL
pour que le professeur ait les mêmes données que vous
"""

import subprocess
import os
import sys

def export_database():
    container = "senstade_mysql"
    user = "senstade_2dc9ce0410f4bc5b"
    password = "T,*ujEi%Dm&h:!j(bmj)FNFd*8*oEz{g7_AXNn.CUPd4)2NsOA@b"
    db_name = "senstade_ce0acb2d11115a99"
    output_file = "Database/senstade_data_complete.sql"
    
    cmd = [
        "docker", "exec", container,
        "mysqldump",
        f"-u{user}",
        f"-p{password}",
        db_name
    ]
    
    print("📊 Début de l'export des données...")
    print(f"Container: {container}")
    print(f"Base de données: {db_name}")
    print(f"Fichier de sortie: {output_file}")
    print()
    
    try:
        with open(output_file, 'w') as f:
            result = subprocess.run(cmd, stdout=f, stderr=subprocess.DEVNULL, timeout=60)
        
        if result.returncode == 0:
            size = os.path.getsize(output_file)
            with open(output_file, 'r') as f:
                lines = len(f.readlines())
            
            print("✅ Export réussi!")
            print(f"📄 Fichier créé: {output_file}")
            print(f"📊 Taille: {size / 1024:.2f} KB")
            print(f"📈 Nombre de lignes: {lines}")
            return True
        else:
            print("❌ Erreur lors de l'export")
            return False
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

if __name__ == "__main__":
    success = export_database()
    sys.exit(0 if success else 1)
