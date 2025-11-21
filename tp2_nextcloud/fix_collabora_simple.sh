#!/bin/bash

echo "🚀 Configuration Collabora - Alternative sans sudo"
echo "================================================"

# 1. Configuration directe via fichier config
echo "📝 Configuration directe..."

# Configuration via variables d'environnement du container
docker exec nextcloud-app php occ app:enable richdocuments
docker exec nextcloud-app php occ config:app:set richdocuments wopi_url --value="https://nextcloud.local/"
docker exec nextcloud-app php occ config:app:set richdocuments collabora_server --value="http://collabora:9980"
docker exec nextcloud-app php occ config:app:set richdocuments disable_certificate_verification --value="yes"

# 2. Vérifier la configuration
echo "🔍 Vérification configuration..."
docker exec nextcloud-app php occ config:list richdocuments

# 3. Redémarrer les services
echo "🔄 Redémarrage des services..."
docker compose restart collabora
sleep 5
docker compose restart nextcloud

echo "✅ Configuration terminée !"
echo ""
echo "🌐 Testez maintenant :"
echo "1. https://nextcloud.local (testuser/UserTest2026)"
echo "2. Bouton '+' → Nouveau document"
echo "3. Choisir 'Document texte'"