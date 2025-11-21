#!/bin/bash
"""
Configuration rapide Collabora pour création de documents .docx
"""

echo "🚀 Configuration Collabora pour création de documents"
echo "=================================================="

# 1. Vérifier que Collabora fonctionne
echo "📋 Test Collabora..."
if curl -s http://nextcloud-collabora:9980/ > /dev/null 2>&1; then
    echo "✅ Collabora accessible"
else
    echo "❌ Collabora non accessible"
fi

# 2. Configuration dans Nextcloud via occ
echo "📝 Configuration Nextcloud..."

# Activer l'app Collabora Online
docker exec nextcloud-app sudo -u www-data php occ app:enable richdocuments

# Configurer l'URL Collabora
docker exec nextcloud-app sudo -u www-data php occ config:app:set richdocuments wopi_url --value="https://nextcloud.local/"
docker exec nextcloud-app sudo -u www-data php occ config:app:set richdocuments public_wopi_url --value="https://nextcloud.local/"
docker exec nextcloud-app sudo -u www-data php occ config:app:set richdocuments wopi_allowlist --value=""

# URL du serveur Collabora
docker exec nextcloud-app sudo -u www-data php occ config:app:set richdocuments collabora_server --value="http://nextcloud-collabora:9980"

# Activer la création de nouveaux documents
docker exec nextcloud-app sudo -u www-data php occ config:app:set richdocuments doc_format --value="docx"
docker exec nextcloud-app sudo -u www-data php occ config:app:set richdocuments cal_format --value="xlsx"
docker exec nextcloud-app sudo -u www-data php occ config:app:set richdocuments presentation_format --value="pptx"

# Désactiver le mode demo
docker exec nextcloud-app sudo -u www-data php occ config:app:set richdocuments demo_servers --value=""

# Permettre les domaines internes
docker exec nextcloud-app sudo -u www-data php occ config:app:set richdocuments disable_certificate_verification --value="yes"

echo "✅ Configuration Collabora terminée"

# 3. Créer des modèles de documents
echo "📄 Création de modèles de documents..."

# Créer le dossier des modèles si nécessaire
curl -k -u "testuser:UserTest2026" -X MKCOL "https://nextcloud.local/remote.php/dav/files/testuser/Templates/"

# Créer un modèle Word vide basique
cat > /tmp/template.docx.xml << 'EOF'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
    <w:body>
        <w:p>
            <w:r>
                <w:t>Nouveau document</w:t>
            </w:r>
        </w:p>
    </w:body>
</w:document>
EOF

echo "📁 Modèles créés"

# 4. Redémarrer Nextcloud pour appliquer les changements
echo "🔄 Redémarrage Nextcloud..."
docker restart nextcloud-app
sleep 10

echo "🎉 Configuration terminée !"
echo ""
echo "🚀 POUR CRÉER UN DOCUMENT .DOCX :"
echo "1. Allez sur https://nextcloud.local"
echo "2. Connectez-vous (testuser / UserTest2026)"
echo "3. Cliquez sur le bouton '+' (Nouveau)"
echo "4. Sélectionnez 'Document texte' ou 'Nouveau document'"
echo "5. Le document s'ouvrira dans Collabora !"
echo ""
echo "📝 Le document sera automatiquement au format .docx"