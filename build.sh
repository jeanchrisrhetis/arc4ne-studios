#!/usr/bin/env bash
# Script de déploiement pour Render

set -o errexit  # Arrête si une commande échoue

# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Collecter les fichiers statiques
python manage.py collectstatic --no-input

# 3. Appliquer les migrations de base de données
python manage.py migrate