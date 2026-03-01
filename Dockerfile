# Utilisez une image Python avec les dépendances build
FROM python:3.11

# Définir le répertoire de travail
WORKDIR /app

# Copier les requirements
COPY requirements.txt .

# Installer les dépendances Python
RUN pip install --no-cache-dir -r requirements.txt

# Copier le code de l'application
COPY . .

# Exposer le port
EXPOSE 8000

# Variables d'environnement par défaut
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Commande de démarrage
CMD ["python", "-m", "uvicorn", "App.www.senstade:app", "--host", "0.0.0.0", "--port", "8000"]
