#!/bin/bash

echo "🔧 Configuration complète Nextcloud + Collabora pour édition directe"
echo "=================================================================="

# 1. Nettoyer le cache Nextcloud
echo "🧹 Nettoyage cache Nextcloud..."
docker exec nextcloud-app php occ files:cleanup
docker exec nextcloud-app php occ maintenance:mimetype:update-db

# 2. Configurer les permissions utilisateur
echo "👤 Configuration permissions testuser..."
docker exec nextcloud-app php occ user:setting testuser files quota "5 GB"
docker exec nextcloud-app php occ user:setting testuser core lang "fr"

# 3. Configuration avancée richdocuments
echo "📝 Configuration avancée richdocuments..."
docker exec nextcloud-app php occ config:app:set richdocuments use_groups --value=""
docker exec nextcloud-app php occ config:app:set richdocuments canonical_webroot --value=""
docker exec nextcloud-app php occ config:app:set richdocuments watermark_text --value=""

# 4. Redémarrer les services
echo "🔄 Redémarrage services..."
docker restart nextcloud-collabora
sleep 5
docker restart nextcloud-app
sleep 10

# 5. Vérification finale
echo "✅ Vérification configuration..."
docker exec nextcloud-app php occ richdocuments:activate-config

echo ""
echo "🎯 TEST MAINTENANT :"
echo "1. https://nextcloud.local"
echo "2. testuser / UserTest2026"
echo "3. Créer nouveau document : Bouton '+' → Document texte"
echo "4. Ou cliquer sur un .docx existant pour l'éditer"
echo ""
echo "📝 Si ça ne marche toujours pas :"
echo "   - Essayez en navigation privée"
echo "   - Videz le cache du navigateur"
echo "   - Attendez 60 secondes (première connexion Collabora)"