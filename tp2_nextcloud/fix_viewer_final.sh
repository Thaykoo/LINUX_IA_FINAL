#!/bin/bash

echo "🔧 CORRECTION FINALE : Forcer Collabora comme viewer par défaut"
echo "==========================================================="

# 1. Désactiver le viewer par défaut du système
echo "❌ Désactivation viewers système..."
docker exec nextcloud-app php occ config:app:set viewer enabled --value="no"
docker exec nextcloud-app php occ config:app:set files_pdfviewer enabled --value="no"

# 2. Forcer richdocuments comme handler principal
echo "📝 Configuration richdocuments comme handler principal..."
docker exec nextcloud-app php occ config:app:set richdocuments default_enable --value="yes"

# 3. Désactiver complètement les autres éditeurs
echo "🚫 Désactivation éditeurs concurrents..."
docker exec nextcloud-app php occ app:disable files_texteditor 2>/dev/null || true
docker exec nextcloud-app php occ app:disable text 2>/dev/null || true

# 4. Forcer l'association MIME explicite
echo "🔗 Association MIME explicite..."
docker exec nextcloud-app php occ config:system:set preview_office_cl_parameters --value="--headless --nologo --nofirststartwizard --invisible --norestore --convert-to pdf --outdir"

# 5. Nettoyer complètement le cache des associations
echo "🧹 Nettoyage cache associations..."
docker exec nextcloud-app php occ maintenance:mimetype:update-db --repair-filecache
docker exec nextcloud-app rm -rf /var/www/html/data/*/files_cache/

# 6. Redémarrer Nextcloud pour forcer la prise en compte
echo "🔄 Redémarrage forcé..."
docker restart nextcloud-app
sleep 15

# 7. Réactiver richdocuments avec force
echo "✅ Réactivation richdocuments..."
docker exec nextcloud-app php occ app:disable richdocuments
sleep 3
docker exec nextcloud-app php occ app:enable richdocuments

# 8. Configuration finale
echo "⚡ Configuration finale..."
docker exec nextcloud-app php occ config:app:set richdocuments wopi_url --value="http://collabora:9980/"
docker exec nextcloud-app php occ config:app:set richdocuments public_wopi_url --value="https://nextcloud.local/"

echo ""
echo "🎯 MAINTENANT :"
echo "1. Attendez 30 secondes"
echo "2. Rechargez Nextcloud (F5)"
echo "3. Essayez le bouton '+' → Document texte"
echo "4. OU cliquez sur un .docx existant"
echo ""
echo "💡 Si ça propose encore xdg-open :"
echo "   → Clic DROIT sur le fichier → Ouvrir avec → Collabora Online"