#!/bin/bash

echo "🔍 DIAGNOSTIC AVANCÉ - PROBLÈME COLLABORA"
echo "========================================"

# 1. Vérifier la configuration actuelle de Collabora
echo "📋 Configuration Collabora dans Nextcloud:"
docker compose exec -u www-data nextcloud php occ config:list richdocuments

echo ""
echo "📋 Test de connectivité interne Collabora:"

# 2. Tester Collabora depuis Nextcloud
COLLABORA_INTERNAL=$(docker compose exec nextcloud curl -s -o /dev/null -w "%{http_code}" http://collabora:9980 2>/dev/null)
echo "   Internal Collabora (collabora:9980): HTTP $COLLABORA_INTERNAL"

# 3. Tester la découverte WOPI depuis l'intérieur
DISCOVERY_INTERNAL=$(docker compose exec nextcloud curl -s -o /dev/null -w "%{http_code}" http://collabora:9980/hosting/discovery 2>/dev/null)
echo "   Discovery internal: HTTP $DISCOVERY_INTERNAL"

# 4. Tester les URLs externes
echo ""
echo "📋 Test URLs externes:"
EXTERNAL_DISCOVERY=$(curl -s -o /dev/null -w "%{http_code}" -k https://nextcloud.local/hosting/discovery 2>/dev/null)
echo "   External Discovery: HTTP $EXTERNAL_DISCOVERY"

# 5. Vérifier le contenu de la découverte
echo ""
echo "📋 Contenu Discovery (premiers 500 caractères):"
curl -s -k https://nextcloud.local/hosting/discovery 2>/dev/null | head -c 500
echo ""

# 6. Test de l'URL WOPI directe
echo ""
echo "📋 Test URL WOPI interne:"
WOPI_TEST=$(docker compose exec nextcloud curl -s -o /dev/null -w "%{http_code}" "http://collabora:9980/hosting/wopi/files" 2>/dev/null)
echo "   WOPI files endpoint: HTTP $WOPI_TEST"

# 7. Vérifier les variables d'environnement Collabora
echo ""
echo "📋 Variables d'environnement Collabora:"
docker compose exec collabora printenv | grep -E "(domain|WOPI|COOL)" || echo "   Aucune variable WOPI trouvée"

echo ""
echo "📋 Configuration réseau Docker:"
docker compose exec nextcloud nslookup collabora || echo "   Erreur résolution DNS"

echo ""
echo "🔧 CORRECTION SUGGÉRÉE:"
echo "Le problème vient probablement de l'URL de découverte."
echo "Essayons de reconfigurer avec l'URL interne..."