#!/bin/bash

echo "🔧 VÉRIFICATION FINALE CONFIGURATION COLLABORA"
echo "============================================="

# Vérifier la configuration Collabora
echo "📋 Configuration actuelle Collabora :"
echo ""

echo "🔗 URL WOPI :"
docker compose exec nextcloud php occ config:app:get richdocuments wopi_url

echo ""
echo "🔗 URL WOPI Publique :"
docker compose exec nextcloud php occ config:app:get richdocuments public_wopi_url

echo ""
echo "📄 Actions par défaut pour fichiers Office :"
echo "DOCX :" $(docker compose exec nextcloud php occ config:app:get files default_action_docx)
echo "XLSX :" $(docker compose exec nextcloud php occ config:app:get files default_action_xlsx) 
echo "PPTX :" $(docker compose exec nextcloud php occ config:app:get files default_action_pptx)

echo ""
echo "🎯 TEST COLLABORA :"
echo "Tentative de connexion à Collabora..."

# Test connexion Collabora
curl -k -s "https://nextcloud.local:9980/hosting/discovery" | head -3

echo ""
echo ""
echo "✅ INSTRUCTIONS FINALES :"
echo "========================"
echo ""
echo "1. 🌐 Allez sur : https://nextcloud.local"
echo "2. 🔑 Connectez-vous : testuser / UserTest2026"
echo "3. 📁 Allez dans 'Fichiers'"
echo "4. ⬆️  Uploadez un fichier .docx"
echo "5. 👆 Cliquez sur le fichier .docx"
echo ""
echo "🎯 RÉSULTAT ATTENDU :"
echo "   ✅ Le fichier s'ouvre dans Collabora (dans le navigateur)"
echo "   ❌ PAS de téléchargement automatique"
echo ""
echo "🔧 Si ça télécharge encore :"
echo "   - Allez dans Paramètres → Administration → Collabora Online"
echo "   - Vérifiez que l'URL est : https://nextcloud.local:9980"
echo "   - Testez la connexion"
echo ""