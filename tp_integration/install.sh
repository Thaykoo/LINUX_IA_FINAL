#!/bin/bash

# Script d'installation et de configuration pour l'intégration TP1+TP2
# Ce script configure l'environnement pour faire fonctionner le RAG avec Nextcloud

echo "🚀 Installation de l'intégration Nextcloud + RAG + LLM"
echo "=" * 60

# 1. Création de l'environnement virtuel
echo "📦 Création de l'environnement virtuel Python..."
python3 -m venv venv_integration
source venv_integration/bin/activate

# 2. Installation des dépendances
echo "📚 Installation des dépendances..."
pip install --upgrade pip
pip install -r requirements.txt

# 3. Vérification de Nextcloud
echo "🔍 Vérification de l'accès à Nextcloud..."
python3 -c "
import requests
import urllib3
urllib3.disable_warnings()
try:
    response = requests.get('https://nextcloud.local', verify=False, timeout=5)
    print('✅ Nextcloud accessible')
except Exception as e:
    print(f'❌ Nextcloud non accessible: {e}')
"

# 4. Test du connecteur Nextcloud
echo "🔗 Test du connecteur Nextcloud..."
python3 nextcloud_connector.py

echo ""
echo "✅ Installation terminée !"
echo ""
echo "📋 Pour lancer la démonstration:"
echo "   source venv_integration/bin/activate"
echo "   python3 demo_integration.py"
echo ""
echo "📋 Pour tester individuellement:"
echo "   python3 nextcloud_connector.py  # Test connexion Nextcloud"
echo "   python3 nextcloud_rag.py        # Test RAG complet"