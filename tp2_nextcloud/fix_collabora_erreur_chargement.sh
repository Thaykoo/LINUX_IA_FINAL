#!/bin/bash

echo "🔧 CORRECTION COMPLÈTE COLLABORA - ERREUR CHARGEMENT"
echo "===================================================="
echo ""

# Le problème : Collabora essaie d'utiliser https://collabora:9980 
# qui n'est pas accessible depuis le navigateur

echo "📋 SOLUTION : Modifier la configuration Collabora pour utiliser"
echo "   les routes proxy via nextcloud.local"
echo ""

echo "1️⃣  Configuration WOPI avec alias..."

# Configurer les alias WOPI
docker compose exec -u www-data nextcloud php occ config:app:set richdocuments wopi_url --value="http://collabora:9980"

# Forcer l'URL publique à utiliser nextcloud.local avec les routes proxy
docker compose exec -u www-data nextcloud php occ config:app:set richdocuments wopi_callback_url --value="https://nextcloud.local"

# Configurer pour utiliser les routes /browser et /hosting
docker compose exec -u www-data nextcloud php occ config:app:set richdocuments public_wopi_url --value="https://nextcloud.local"

echo ""
echo "2️⃣  Désactivation vérification certificats..."
docker compose exec -u www-data nextcloud php occ config:app:set richdocuments disable_certificate_verification --value="yes"

echo ""
echo "3️⃣  Configuration mode Collabora..."
# Forcer le mode de connexion
docker compose exec -u www-data nextcloud php occ config:app:set richdocuments wopi_allowlist --value=""

echo ""
echo "4️⃣  Redémarrage services..."
docker compose restart collabora nextcloud nginx

echo ""
echo "⏳ Attente redémarrage (15 secondes)..."
sleep 15

echo ""
echo "✅ Configuration terminée !"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🧪 TESTEZ MAINTENANT :"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "1. Ouvrir navigation privée (Ctrl+Shift+N)"
echo "2. Aller à : https://nextcloud.local"
echo "3. Login : testuser / UserTest2026"
echo "4. Ouvrir Test-Documents"
echo "5. DOUBLE-CLIQUER sur un fichier .docx"
echo ""
echo "Si l'erreur persiste, le problème vient de la configuration"
echo "réseau entre Nextcloud et Collabora. Je vais créer une"
echo "solution alternative."
echo ""