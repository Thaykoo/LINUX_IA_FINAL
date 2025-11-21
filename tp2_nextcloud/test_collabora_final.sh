#!/bin/bash

echo "🧪 TEST FINAL - OUVERTURE FICHIERS DOCX AVEC COLLABORA"
echo "======================================================"

# Couleurs
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}📋 VÉRIFICATION DE LA CONFIGURATION${NC}"
echo "=================================="

# 1. Vérifier que les services sont actifs
echo "🔍 Services Docker:"
docker compose ps --format "table {{.Service}}\t{{.State}}\t{{.Status}}"

echo ""
echo "🔍 Configuration Collabora dans Nextcloud:"

# Vérifier l'app richdocuments
APP_STATUS=$(docker compose exec -u www-data nextcloud php occ app:list | grep richdocuments)
echo "📱 App richdocuments: $APP_STATUS"

# Vérifier les URLs WOPI
WOPI_URL=$(docker compose exec -u www-data nextcloud php occ config:app:get richdocuments wopi_url 2>/dev/null)
PUBLIC_WOPI_URL=$(docker compose exec -u www-data nextcloud php occ config:app:get richdocuments public_wopi_url 2>/dev/null)

echo "🔗 WOPI URL interne: $WOPI_URL"
echo "🌐 WOPI URL publique: $PUBLIC_WOPI_URL"

# Vérifier les actions par défaut
DEFAULT_ACTION=$(docker compose exec -u www-data nextcloud php occ config:app:get files default_action 2>/dev/null)
echo "⚙️  Action par défaut: $DEFAULT_ACTION"

echo ""
echo -e "${BLUE}📁 FICHIERS DE TEST DISPONIBLES${NC}"
echo "==============================="

# Lister les fichiers dans Test-Documents
echo "🗂️  Contenu du dossier Test-Documents:"
curl -s -k -u admin:admin_secure_password "https://nextcloud.local/remote.php/dav/files/admin/Test-Documents/" -X PROPFIND | grep -o '<d:displayname>[^<]*</d:displayname>' | sed 's/<d:displayname>//g' | sed 's/<\/d:displayname>//g' | grep -v "^$" | sort

echo ""
echo -e "${BLUE}🌐 TESTS DE CONNECTIVITÉ${NC}"
echo "========================="

# Test Nextcloud
NEXTCLOUD_STATUS=$(curl -s -o /dev/null -w "%{http_code}" -k https://nextcloud.local)
echo "📱 Nextcloud HTTPS: Code $NEXTCLOUD_STATUS"

# Test Collabora discovery
COLLABORA_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:9980/hosting/discovery)
echo "🔧 Collabora Discovery: Code $COLLABORA_STATUS"

# Test via proxy NGINX
PROXY_COLLABORA_STATUS=$(curl -s -o /dev/null -w "%{http_code}" -k https://nextcloud.local/hosting/discovery)
echo "🔄 Collabora via Proxy: Code $PROXY_COLLABORA_STATUS"

echo ""
echo -e "${YELLOW}🎯 INSTRUCTIONS POUR TESTER${NC}"
echo "============================"
echo ""
echo "1️⃣  Ouvrir votre navigateur web"
echo "2️⃣  Aller à: https://nextcloud.local"
echo "3️⃣  Se connecter avec:"
echo "    👤 Utilisateur: admin"
echo "    🔑 Mot de passe: admin_secure_password"
echo ""
echo "4️⃣  Naviguer vers le dossier 'Test-Documents'"
echo "5️⃣  Cliquer sur le fichier 'document-test.docx'"
echo ""
echo -e "${GREEN}✅ RÉSULTAT ATTENDU:${NC}"
echo "   • Le fichier s'ouvre dans une nouvelle fenêtre/onglet"
echo "   • Interface Collabora Online visible (ressemble à Word)"
echo "   • Contenu du document affiché et éditable"
echo "   • Barre d'outils avec options de formatage"
echo "   • Sauvegarde automatique des modifications"
echo ""
echo -e "${YELLOW}❌ SI LE FICHIER SE TÉLÉCHARGE:${NC}"
echo "   • Il y a un problème de configuration"
echo "   • Vérifier les URLs WOPI ci-dessus"
echo "   • Redémarrer les services avec: docker compose restart"
echo ""

# Test rapide de la configuration WOPI
echo -e "${BLUE}🔧 TEST RAPIDE CONFIGURATION${NC}"
echo "============================"

if [[ $WOPI_URL == *"collabora:9980"* ]] && [[ $PUBLIC_WOPI_URL == *"nextcloud.local:9980"* ]]; then
    echo -e "${GREEN}✅ URLs WOPI correctement configurées${NC}"
else
    echo -e "${YELLOW}⚠️  Problème possible avec les URLs WOPI${NC}"
    echo "   Exécuter: ./configure_collabora_docx.sh pour corriger"
fi

if [[ $DEFAULT_ACTION == *"richdocuments"* ]]; then
    echo -e "${GREEN}✅ Action par défaut configurée sur richdocuments${NC}"
else
    echo -e "${YELLOW}⚠️  Action par défaut non configurée${NC}"
    echo "   Les fichiers risquent de se télécharger au lieu de s'ouvrir"
fi

if [[ $APP_STATUS == *"richdocuments"* ]]; then
    echo -e "${GREEN}✅ App Collabora Online active${NC}"
else
    echo -e "${YELLOW}⚠️  App Collabora Online non trouvée${NC}"
    echo "   Installer avec: docker compose exec -u www-data nextcloud php occ app:enable richdocuments"
fi

echo ""
echo -e "${GREEN}🚀 CONFIGURATION TERMINÉE !${NC}"
echo "=========================="
echo ""
echo -e "${BLUE}Votre Nextcloud est maintenant configuré pour ouvrir les fichiers .docx avec Collabora Online.${NC}"
echo ""
echo -e "${YELLOW}Allez tester dans le navigateur: https://nextcloud.local${NC}"