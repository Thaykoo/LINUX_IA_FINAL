#!/bin/bash

echo "🔧 Correction du problème de téléchargement au lieu d'ouverture"
echo "============================================================="

# 1. Désactiver et réactiver l'app richdocuments
echo "🔄 Réinitialisation app richdocuments..."
docker exec nextcloud-app php occ app:disable richdocuments
docker exec nextcloud-app php occ app:enable richdocuments

# 2. Configuration forcée des types de fichiers
echo "📝 Configuration types de fichiers..."
docker exec nextcloud-app php occ config:app:set richdocuments types --value="filesystem"

# 3. Configuration des formats supportés
echo "📄 Configuration formats Office..."
docker exec nextcloud-app php occ config:app:set richdocuments doc_format --value="ooxml"
docker exec nextcloud-app php occ config:app:set richdocuments cal_format --value="ooxml"  
docker exec nextcloud-app php occ config:app:set richdocuments presentation_format --value="ooxml"

# 4. Forcer l'association des extensions
echo "🔗 Association des extensions..."
docker exec nextcloud-app php occ config:app:set richdocuments secure_view_option --value="false"
docker exec nextcloud-app php occ config:app:set richdocuments watermark_text --value=""

# 5. URL publique simplifiée
echo "🌐 Configuration URL publique..."
docker exec nextcloud-app php occ config:app:set richdocuments public_wopi_url --value="http://localhost:9980"

# 6. Nettoyer le cache complètement
echo "🧹 Nettoyage cache complet..."
docker exec nextcloud-app php occ files:scan --all
docker exec nextcloud-app php occ maintenance:mimetype:update-js
docker exec nextcloud-app php occ maintenance:repair

# 7. Redémarrer pour forcer la prise en compte
echo "🔄 Redémarrage pour appliquer..."
docker restart nextcloud-app nextcloud-collabora

echo ""
echo "✅ Configuration terminée !"
echo ""
echo "🎯 MAINTENANT :"
echo "1. Attendez 30 secondes que les services redémarrent"
echo "2. Allez sur https://nextcloud.local"  
echo "3. Rechargez la page (F5)"
echo "4. Cliquez sur un fichier .docx"
echo "5. → Il devrait s'OUVRIR dans Collabora, pas se télécharger !"
echo ""
echo "💡 Si ça ne marche toujours pas :"
echo "   - Essayez le bouton '+' → Document texte (nouveau document)"
echo "   - Videz le cache du navigateur (Ctrl+Shift+R)"
echo "   - Essayez en navigation privée"