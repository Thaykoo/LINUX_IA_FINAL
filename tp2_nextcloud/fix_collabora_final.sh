#!/bin/bash

echo "🔧 CORRECTION DÉFINITIVE - PROBLÈME COLLABORA"
echo "============================================="

# 1. Arrêter et nettoyer la configuration actuelle
echo "📋 Étape 1: Nettoyage de la configuration"

# Désactiver temporairement l'app
docker compose exec -u www-data nextcloud php occ app:disable richdocuments
sleep 2

# Supprimer toute la configuration
docker compose exec -u www-data nextcloud php occ config:app:delete richdocuments wopi_url
docker compose exec -u www-data nextcloud php occ config:app:delete richdocuments public_wopi_url
docker compose exec -u www-data nextcloud php occ config:app:delete richdocuments wopi_allowlist
docker compose exec -u www-data nextcloud php occ config:app:delete richdocuments disable_certificate_verification
docker compose exec -u www-data nextcloud php occ config:app:delete richdocuments doc_format
docker compose exec -u www-data nextcloud php occ config:app:delete richdocuments wopi_callback_url

echo "✅ Configuration nettoyée"

# 2. Redémarrer Collabora
echo ""
echo "📋 Étape 2: Redémarrage de Collabora"
docker compose restart collabora
sleep 10

# 3. Réactiver et reconfigurer avec les bonnes URLs
echo ""
echo "📋 Étape 3: Configuration avec URLs internes"

# Réactiver l'app
docker compose exec -u www-data nextcloud php occ app:enable richdocuments

# Configuration avec URL interne Docker
docker compose exec -u www-data nextcloud php occ config:app:set richdocuments wopi_url --value="http://collabora:9980/"
docker compose exec -u www-data nextcloud php occ config:app:set richdocuments disable_certificate_verification --value="yes"

echo "✅ Configuration interne appliquée"

# 4. Test de la nouvelle configuration
echo ""
echo "📋 Étape 4: Test de la configuration"

# Vérifier la connectivité interne
COLLABORA_TEST=$(docker compose exec nextcloud curl -s -o /dev/null -w "%{http_code}" http://collabora:9980/hosting/discovery 2>/dev/null)
if [ "$COLLABORA_TEST" = "200" ]; then
    echo "✅ Collabora accessible en interne"
else
    echo "❌ Problème connectivité interne: $COLLABORA_TEST"
fi

# 5. Forcer la découverte
echo ""
echo "📋 Étape 5: Forçage de la découverte WOPI"

# Forcer la redécouverte
docker compose exec -u www-data nextcloud php occ config:app:set richdocuments wopi_url --value="http://collabora:9980/"

# 6. Redémarrer Nextcloud
echo ""
echo "📋 Étape 6: Redémarrage de Nextcloud"
docker compose restart nextcloud
sleep 15

# 7. Vérification finale
echo ""
echo "📋 Étape 7: Vérification finale"

docker compose exec -u www-data nextcloud php occ config:list richdocuments

echo ""
echo "✅ CORRECTION TERMINÉE"
echo "====================="

echo ""
echo "🧪 NOUVEAU TEST À EFFECTUER:"
echo "1. Attendre 30 secondes que Nextcloud redémarre complètement"
echo "2. Rafraîchir la page Nextcloud (Ctrl+F5)"
echo "3. Aller dans Test-Documents"
echo "4. Essayer d'ouvrir document-collabora-test.docx"

echo ""
echo "🔧 SI LE PROBLÈME PERSISTE:"
echo "Cela peut être dû à un cache navigateur ou à un problème"
echo "avec les certificats. Essayez:"
echo "1. Ouvrir un onglet privé/incognito"
echo "2. Vider le cache navigateur"
echo "3. Accepter tous les certificats SSL"

echo ""
echo "💡 ALTERNATIVE:"
echo "Si Collabora ne fonctionne toujours pas, nous pouvons"
echo "utiliser l'app 'Text' native de Nextcloud qui fonctionne"
echo "parfaitement pour les documents Markdown et texte."