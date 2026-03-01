#!/bin/bash

# Script de démarrage sécurisé de SenStade
# Génère les credentials, crée les certificats SSL et démarre les services

set -e

PROJECT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
cd "$PROJECT_DIR"

echo "=================================="
echo "🚀 SenStade - Démarrage"
echo "=================================="

# === 1. Générer les credentials sécurisés ===
echo ""
echo "🔐 Étape 1: Génération des credentials sécurisés..."

if [ ! -f ".env" ]; then
    echo "Création du fichier .env avec credentials sécurisés..."
    python3 -c "
from App.www.credentials_generator import SecureCredentialsGenerator
SecureCredentialsGenerator.generate_env_file_safe('.env')
"
    echo "✅ Credentials générés"
else
    echo "ℹ️  Fichier .env déjà existant (skipping)"
fi

# Charger les variables d'environnement (safe pour les caractères spéciaux)
# Note: Docker Compose gère le .env automatiquement, pas besoin de sourcer
if [ -f ".env" ]; then
    export $(grep -v '^#' .env | grep -v '^\s*$' | cut -d= -f1)
fi

# === 2. Créer les répertoires nécessaires ===
echo ""
echo "📁 Étape 2: Création des répertoires..."
mkdir -p App/front/assets/contents/uploads/qrcodes
mkdir -p logs
mkdir -p Database
mkdir -p certs
echo "✅ Répertoires créés"

# === 3. Générer les certificats SSL auto-signés ===
echo ""
echo "🔒 Étape 3: Génération des certificats SSL..."

if [ ! -f "certs/cert.pem" ] || [ ! -f "certs/key.pem" ]; then
    echo "Création des certificats SSL auto-signés..."
    openssl req -x509 -newkey rsa:4096 -nodes -out certs/cert.pem -keyout certs/key.pem -days 365 \
        -subj "/C=SN/ST=Dakar/L=Dakar/O=SenStade/CN=localhost" \
        2>/dev/null || true
    
    chmod 600 certs/key.pem
    chmod 644 certs/cert.pem
    echo "✅ Certificats SSL générés (auto-signés pour développement)"
else
    echo "ℹ️  Certificats SSL existants"
fi

# === 4. Vérifier Docker ===
echo ""
echo "🐳 Étape 4: Vérification de Docker..."

if ! command -v docker &> /dev/null; then
    echo "❌ Docker n'est pas installé"
    echo "Veuillez installer Docker et Docker Compose"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose n'est pas installé"
    echo "Veuillez installer Docker et Docker Compose"
    exit 1
fi

echo "✅ Docker et Docker Compose détectés"

# === 5. Arrêter les anciens services ===
echo ""
echo "🛑 Arrêt des services existants..."
docker-compose down --remove-orphans 2>/dev/null || true

# === 6. Démarrer les services ===
echo ""
echo "🚀 Lancement des services..."
echo "- MySQL (port 3306)"
echo "- FastAPI (port 8000)"
echo "- Nginx HTTPS (port 2026)"

docker-compose up -d

echo ""
echo "⏳ Attente du démarrage des services..."
sleep 10

# === 7. Vérifier les services ===
echo ""
echo "✅ Services démarrés:"
echo ""
docker-compose ps
echo ""

# === 8. Afficher les informations d'accès ===
echo ""
echo "=================================="
echo "✅ SenStade est maintenant en ligne!"
echo "=================================="
echo ""
echo "📊 ACCÈS À LA PLATEFORME:"
echo "  - API: https://localhost:2026"
echo "  - Documentation: https://localhost:2026/docs"
echo "  - ReDoc: https://localhost:2026/redoc"
echo ""
echo "🔐 CREDENTIALS DE BASE DE DONNÉES:"
echo "  - DB User: $DB_USER"
echo "  - DB Password: $(echo $DB_PASSWORD | cut -c1-5)... (masqué)"
echo "  - DB Name: $DB_NAME"
echo ""
echo "📚 COMMANDES UTILES:"
echo "  - Logs: docker-compose logs -f"
echo "  - Logs app: docker-compose logs -f app"
echo "  - Logs MySQL: docker-compose logs -f mysql"
echo "  - Arrêter: docker-compose down"
echo "  - Redémarrer: docker-compose restart"
echo ""
echo "⚠️  NOTES IMPORTANTES:"
echo "  - Les certificats SSL sont auto-signés (développement)"
echo "  - Ne commitez PAS le fichier .env dans git"
echo "  - Gardez les credentials sécurisés"
echo ""
echo "=================================="
