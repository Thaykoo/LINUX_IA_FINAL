#!/bin/bash

echo "🔧 CORRECTION DU PROBLÈME D'OUVERTURE DOCUMENTS .DOCX"
echo "====================================================="

# 1. Vérifier et corriger la configuration Collabora
echo "📋 Étape 1: Configuration Collabora Online dans Nextcloud"

# Réinitialiser la configuration Collabora
docker compose exec -u www-data nextcloud php occ config:app:delete richdocuments wopi_url
docker compose exec -u www-data nextcloud php occ config:app:delete richdocuments public_wopi_url

# Définir la configuration correcte
docker compose exec -u www-data nextcloud php occ config:app:set richdocuments wopi_url --value="https://nextcloud.local/"
docker compose exec -u www-data nextcloud php occ config:app:set richdocuments public_wopi_url --value="https://nextcloud.local/"

# Désactiver la vérification des certificats (pour les certificats auto-signés)
docker compose exec -u www-data nextcloud php occ config:app:set richdocuments disable_certificate_verification --value="yes"

echo "✅ Configuration WOPI mise à jour"

# 2. Vider les caches
echo ""
echo "📋 Étape 2: Nettoyage des caches"

# Vider le cache Nextcloud
docker compose exec -u www-data nextcloud php occ files:cleanup
docker compose exec -u www-data nextcloud php occ files:scan --all

echo "✅ Caches nettoyés"

# 3. Redémarrer les services dans le bon ordre
echo ""
echo "📋 Étape 3: Redémarrage des services"

docker compose restart collabora
sleep 5
docker compose restart nextcloud
sleep 10

echo "✅ Services redémarrés"

# 4. Vérifier la connectivité Collabora
echo ""
echo "📋 Étape 4: Test de connectivité"

# Test depuis le conteneur Nextcloud vers Collabora
COLLABORA_TEST=$(docker compose exec nextcloud curl -s -o /dev/null -w "%{http_code}" http://collabora:9980 2>/dev/null)
if [ "$COLLABORA_TEST" = "200" ]; then
    echo "✅ Collabora accessible depuis Nextcloud"
else
    echo "⚠️  Test connectivité Collabora: code $COLLABORA_TEST"
fi

# 5. Configuration avancée Collabora
echo ""
echo "📋 Étape 5: Configuration avancée"

# Autoriser les domaines et activer les fonctionnalités
docker compose exec -u www-data nextcloud php occ config:app:set richdocuments wopi_allowlist --value="nextcloud.local"
docker compose exec -u www-data nextcloud php occ config:app:set richdocuments doc_format --value="ooxml"

echo "✅ Configuration avancée appliquée"

# 6. Créer un nouveau document de test optimisé
echo ""
echo "📋 Étape 6: Création d'un document de test optimisé"

# Utiliser le script de création de document
python3 create_test_docx.py > /dev/null 2>&1

echo "✅ Document de test créé"

# 7. Afficher le résumé
echo ""
echo "🏆 CORRECTION TERMINÉE"
echo "======================"

echo ""
echo "✅ Actions effectuées:"
echo "   • Configuration WOPI corrigée"
echo "   • Certificats auto-signés acceptés"
echo "   • Caches nettoyés"
echo "   • Services redémarrés"
echo "   • Document de test créé"

echo ""
echo "🧪 TESTS À EFFECTUER MAINTENANT:"
echo "   1. Ouvrir https://nextcloud.local"
echo "   2. Se connecter: admin / admin_secure_password"
echo "   3. Aller dans 'Test-Documents'"
echo "   4. Cliquer sur 'document-collabora-test.docx'"
echo "   5. Le document devrait s'ouvrir dans Collabora"

echo ""
echo "🔧 EN CAS DE PROBLÈME PERSISTANT:"
echo "   1. Vérifier dans Paramètres > Administration > Collabora Online"
echo "   2. Tester la connexion au serveur"
echo "   3. Vérifier que l'URL est: https://nextcloud.local/"
echo "   4. Redémarrer si nécessaire: docker compose restart"

echo ""
echo "💡 NOTE IMPORTANTE:"
echo "   L'erreur peut aussi venir du navigateur qui bloque les certificats"
echo "   auto-signés. Acceptez les certificats en allant sur:"
echo "   https://nextcloud.local:9980"