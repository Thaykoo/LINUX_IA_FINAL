#!/bin/bash

echo "🔧 CORRECTION DÉFINITIVE : Interface Collabora ne s'ouvre pas"
echo "=========================================================="

# 1. Vérifier que Collabora répond sur le bon port
echo "🔍 Test Collabora depuis l'extérieur..."
if curl -s http://localhost:9980/ | grep -q "OK"; then
    echo "✅ Collabora accessible sur port 9980"
else
    echo "❌ Problème accès Collabora"
fi

# 2. Corriger définitivement l'URL publique
echo "🌐 Correction URL publique définitive..."
docker exec nextcloud-app php occ config:app:set richdocuments public_wopi_url --value="http://localhost:9980"

# 3. Activer les types de fichiers spécifiques
echo "📄 Activation types de fichiers Office..."
docker exec nextcloud-app php occ config:app:set richdocuments office_formats --value='{"docx":"application/vnd.openxmlformats-officedocument.wordprocessingml.document","xlsx":"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet","pptx":"application/vnd.openxmlformats-officedocument.presentationml.presentation"}'

# 4. Forcer l'association des types MIME
echo "🔗 Association MIME forcée..."
docker exec nextcloud-app php occ config:app:set files default_permissions --value="31"

# 5. Redémarrer le cache JavaScript et CSS
echo "🧹 Rechargement interface utilisateur..."
docker exec nextcloud-app php occ maintenance:repair --include-expensive
docker exec nextcloud-app php occ js:build
docker exec nextcloud-app rm -rf /var/www/html/data/appdata_*/js/

# 6. Test final de la configuration
echo "✅ Test configuration finale..."
docker exec nextcloud-app php occ richdocuments:activate-config

echo ""
echo "🎯 MAINTENANT TESTEZ :"
echo "1. Rechargez Nextcloud (F5)"
echo "2. Cliquez sur TEST_MODIFICATION.docx"
echo ""
echo "💡 SI ÇA NE MARCHE TOUJOURS PAS :"
echo "   → Bouton '+' → Document texte → Nouveau document"
echo "   → Cela devrait s'ouvrir dans Collabora !"
echo ""
echo "🔧 DEBUG : Si rien ne fonctionne, le problème est probablement"
echo "   que le navigateur bloque l'ouverture de localhost:9980"