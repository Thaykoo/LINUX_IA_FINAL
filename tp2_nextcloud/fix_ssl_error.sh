#!/bin/bash

echo "🔧 CORRECTION ERREUR SSL COLLABORA"
echo "================================="

echo "🔍 Erreur détectée : SSL/TLS traffic on plain http port"
echo "💡 Solution : Corriger les URLs de configuration"
echo ""

# 1. Le problème : URL publique en HTTPS mais Collabora écoute en HTTP
echo "📝 Configuration correcte..."

# Collabora écoute en HTTP sur le port 9980
# Mais le navigateur doit accéder via HTTPS avec proxy NGINX

# 2. Corriger la configuration
echo "🔧 Correction URLs..."

# URL interne : HTTP (Docker vers Docker)
docker compose exec nextcloud php occ config:app:set richdocuments wopi_url --value="http://collabora:9980"

# URL publique : Utiliser le proxy NGINX sur port 443
docker compose exec nextcloud php occ config:app:set richdocuments public_wopi_url --value="https://nextcloud.local/collabora"

echo ""
echo "🌐 Configuration NGINX pour proxy Collabora..."

# 3. Vérifier si le proxy NGINX existe
echo "📋 Vérification configuration NGINX..."
docker compose exec nginx cat /etc/nginx/conf.d/default.conf | grep -A 5 -B 5 collabora || echo "❌ Proxy Collabora manquant"

echo ""
echo "✅ SOLUTION ALTERNATIVE : Accès direct"
echo "======================================"

# Solution temporaire : accès direct HTTP
docker compose exec nextcloud php occ config:app:set richdocuments public_wopi_url --value="http://nextcloud.local:9980"

# Test de la configuration
echo ""
echo "🧪 Test de la configuration..."
docker compose exec nextcloud php occ richdocuments:activate-config

echo ""
echo "🎯 INSTRUCTION DE TEST :"
echo "======================"
echo ""
echo "1. Allez sur https://nextcloud.local"
echo "2. Uploadez un fichier .docx"
echo "3. Cliquez dessus"
echo ""
echo "⚠️  Si erreur de certificat :"
echo "   - Acceptez le certificat sur http://nextcloud.local:9980"
echo "   - Puis retournez tester le .docx"
echo ""