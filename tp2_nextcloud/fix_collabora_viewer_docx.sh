#!/bin/bash

# Fix Collabora Viewer pour DOCX - Éviter téléchargement, ouvrir dans viewer

echo "🔧 CORRECTION COLLABORA VIEWER POUR DOCX"
echo "======================================="

# 1. Vérifier les apps Nextcloud actives
echo "📋 Vérification des apps Nextcloud..."
docker compose exec nextcloud php occ app:list | grep -E "(richdocuments|files_pdfviewer|viewer)"

echo ""
echo "🔧 Configuration Collabora pour viewer DOCX..."

# 2. Configurer Collabora pour le viewer (pas téléchargement)
docker compose exec nextcloud php occ config:app:set richdocuments wopi_url --value="https://nextcloud.local:9980"
docker compose exec nextcloud php occ config:app:set richdocuments public_wopi_url --value="https://nextcloud.local:9980"

# 3. Forcer l'ouverture en mode viewer pour tous les types Office
docker compose exec nextcloud php occ config:app:set richdocuments doc_format --value="ooxml"
docker compose exec nextcloud php occ config:app:set richdocuments types --value="prevent_download"

# 4. Configuration spécifique viewer
docker compose exec nextcloud php occ config:app:set richdocuments disable_certificate_verification --value="yes"
docker compose exec nextcloud php occ config:app:set richdocuments edit_groups --value=""

# 5. Activer le viewer pour tous les utilisateurs
docker compose exec nextcloud php occ config:app:set richdocuments use_groups --value=""

# 6. Configuration MIME types pour éviter téléchargement
docker compose exec nextcloud php occ config:app:set files default_action_docx --value="richdocuments"
docker compose exec nextcloud php occ config:app:set files default_action_xlsx --value="richdocuments"
docker compose exec nextcloud php occ config:app:set files default_action_pptx --value="richdocuments"

# 7. Redémarrer Collabora pour appliquer
echo "🔄 Redémarrage Collabora..."
docker compose restart collabora

echo ""
echo "✅ CONFIGURATION TERMINÉE !"
echo ""
echo "🎯 MAINTENANT :"
echo "1. Allez sur https://nextcloud.local"
echo "2. Uploadez un fichier .docx"
echo "3. Cliquez dessus → il devrait s'ouvrir dans Collabora viewer"
echo "4. PAS de téléchargement automatique !"
echo ""
echo "📁 Si problème, vérifiez :"
echo "   - Paramètres → Administration → Collabora Online"
echo "   - URL serveur : https://nextcloud.local:9980"
echo ""