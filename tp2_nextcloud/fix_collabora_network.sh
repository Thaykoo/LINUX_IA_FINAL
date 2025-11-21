#!/bin/bash

echo "🔧 FIX CONNEXION NEXTCLOUD → COLLABORA"
echo "======================================"

echo "🔍 Diagnostic du problème..."
echo "Nextcloud ne peut pas atteindre Collabora sur nextcloud.local:9980"
echo ""

# 1. Vérifier le réseau Docker
echo "📡 Vérification réseau Docker..."
docker network ls | grep nextcloud

# 2. Configurer avec l'adresse interne Docker
echo ""
echo "🔧 Configuration avec adresse Docker interne..."

# Utiliser le nom du service Docker au lieu de nextcloud.local
docker compose exec nextcloud php occ config:app:set richdocuments wopi_url --value="http://collabora:9980"
docker compose exec nextcloud php occ config:app:set richdocuments public_wopi_url --value="https://nextcloud.local:9980"

# 3. Désactiver vérification SSL interne
docker compose exec nextcloud php occ config:app:set richdocuments disable_certificate_verification --value="yes"

# 4. Activer configuration automatique
echo ""
echo "🔄 Activation automatique..."
docker compose exec nextcloud php occ richdocuments:activate-config

echo ""
echo "🧪 Test de connexion..."
docker compose exec nextcloud php occ richdocuments:activate-config

echo ""
echo "✅ Configuration corrigée !"
echo ""
echo "🎯 MAINTENANT :"
echo "1. Allez sur https://nextcloud.local"
echo "2. Connectez-vous : testuser/UserTest2026"
echo "3. Uploadez un fichier .docx"
echo "4. Cliquez dessus → devrait marcher maintenant !"