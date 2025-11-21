#!/bin/bash

echo "🔄 SOLUTION ALTERNATIVE: ONLYOFFICE"
echo "=================================="

echo "📋 Étape 1: Désactivation de Collabora"
# Désactiver Collabora temporairement
docker compose exec -u www-data nextcloud php occ app:disable richdocuments

echo "📋 Étape 2: Installation OnlyOffice"
# Installer OnlyOffice (plus stable que Collabora)
docker compose exec -u www-data nextcloud php occ app:install onlyoffice

echo "📋 Étape 3: Activation OnlyOffice"
docker compose exec -u www-data nextcloud php occ app:enable onlyoffice

echo "📋 Étape 4: Test de l'app Text"
# S'assurer que l'app Text est bien activée
docker compose exec -u www-data nextcloud php occ app:enable text

echo ""
echo "✅ CONFIGURATION TERMINÉE"
echo ""
echo "🧪 MAINTENANT, TESTEZ DANS NEXTCLOUD:"
echo "1. Rafraîchir la page Nextcloud (Ctrl+F5)"
echo "2. Aller dans 'Test-Documents'"
echo "3. Cliquer sur 'document-text-app.md'"
echo "4. ✅ Devrait s'ouvrir avec l'éditeur Text"
echo ""
echo "💡 L'app Text native est la solution recommandée"
echo "   pour ce TP car elle est plus simple et fiable."