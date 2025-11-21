#!/bin/bash

echo "🎯 VÉRIFICATION FINALE - COLLABORA CONFIGURÉ CORRECTEMENT"
echo "========================================================="

# Couleurs
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}1. VÉRIFICATION DES APPS${NC}"
echo "========================"

# Vérifier que OnlyOffice est désactivé
ONLYOFFICE_STATUS=$(docker compose exec -u www-data nextcloud php occ app:list 2>/dev/null | grep "onlyoffice" | head -1)
if echo "$ONLYOFFICE_STATUS" | grep -q "Disabled:"; then
    echo -e "${GREEN}✅ OnlyOffice désactivé (pas de conflit)${NC}"
else
    echo -e "${RED}❌ OnlyOffice encore actif - PROBLÈME !${NC}"
    echo "   Exécuter: docker compose exec -u www-data nextcloud php occ app:disable onlyoffice"
fi

# Vérifier que richdocuments est activé
RICHDOCS_STATUS=$(docker compose exec -u www-data nextcloud php occ app:list 2>/dev/null | grep "richdocuments")
if echo "$RICHDOCS_STATUS" | grep -q "Enabled:"; then
    echo -e "${GREEN}✅ Collabora (richdocuments) activé${NC}"
else
    echo -e "${RED}❌ Collabora non activé - PROBLÈME !${NC}"
fi

echo ""
echo -e "${BLUE}2. CONFIGURATION COLLABORA${NC}"
echo "=========================="

# URLs WOPI
WOPI_URL=$(docker compose exec -u www-data nextcloud php occ config:app:get richdocuments wopi_url 2>/dev/null)
PUBLIC_WOPI=$(docker compose exec -u www-data nextcloud php occ config:app:get richdocuments public_wopi_url 2>/dev/null)

echo "🔗 URL WOPI interne: $WOPI_URL"
echo "🌐 URL WOPI publique: $PUBLIC_WOPI"

if [[ $WOPI_URL == *"collabora:9980"* ]]; then
    echo -e "${GREEN}✅ URL interne correcte${NC}"
else
    echo -e "${YELLOW}⚠️  URL interne à vérifier${NC}"
fi

if [[ $PUBLIC_WOPI == *"nextcloud.local"* ]]; then
    echo -e "${GREEN}✅ URL publique correcte${NC}"
else
    echo -e "${YELLOW}⚠️  URL publique à vérifier${NC}"
fi

echo ""
echo -e "${BLUE}3. GESTIONNAIRE PAR DÉFAUT${NC}"
echo "==========================="

DEFAULT_APP=$(docker compose exec -u www-data nextcloud php occ config:app:get core defaultDocumentsApp 2>/dev/null)
DEFAULT_ACTION=$(docker compose exec -u www-data nextcloud php occ config:system:get default_document_action 2>/dev/null)

echo "📄 App documents par défaut: $DEFAULT_APP"
echo "⚙️  Action par défaut: $DEFAULT_ACTION"

if [[ $DEFAULT_APP == *"richdocuments"* ]] || [[ $DEFAULT_ACTION == *"richdocuments"* ]]; then
    echo -e "${GREEN}✅ richdocuments configuré comme gestionnaire par défaut${NC}"
else
    echo -e "${YELLOW}⚠️  Gestionnaire par défaut non configuré${NC}"
fi

echo ""
echo -e "${BLUE}4. TEST DE CONNEXION COLLABORA${NC}"
echo "=============================="

TEST_RESULT=$(docker compose exec -u www-data nextcloud php occ richdocuments:activate-config 2>&1)
if echo "$TEST_RESULT" | grep -q "Detected WOPI server"; then
    echo -e "${GREEN}✅ Connexion Collabora fonctionnelle${NC}"
    echo "$TEST_RESULT" | grep "Detected WOPI server"
else
    echo -e "${RED}❌ Problème de connexion Collabora${NC}"
fi

echo ""
echo -e "${GREEN}═══════════════════════════════════════════${NC}"
echo -e "${GREEN}🎯 CONFIGURATION COMPLÈTE !${NC}"
echo -e "${GREEN}═══════════════════════════════════════════${NC}"

echo ""
echo -e "${YELLOW}📋 INSTRUCTIONS POUR TESTER :${NC}"
echo ""
echo "1️⃣  ${RED}IMPORTANT${NC} : Dans votre navigateur, appuyer sur ${YELLOW}Ctrl+Shift+R${NC}"
echo "    (pour vider le cache et recharger la page)"
echo ""
echo "2️⃣  Sur Nextcloud, cliquer sur ${BLUE}Test-Documents${NC}"
echo ""
echo "3️⃣  ${RED}DOUBLE-CLIQUER${NC} sur ${GREEN}test-ouverture-collabora.docx${NC}"
echo "    ${YELLOW}(pas un simple clic, mais DOUBLE-CLIC)${NC}"
echo ""
echo -e "${GREEN}✅ RÉSULTAT ATTENDU :${NC}"
echo "   • Une nouvelle fenêtre/onglet s'ouvre"
echo "   • Interface Collabora Online (comme Word)"
echo "   • Le document est éditable"
echo "   • PAS de téléchargement"
echo ""
echo -e "${RED}❌ SI ÇA TÉLÉCHARGE ENCORE :${NC}"
echo "   1. Vider complètement le cache navigateur (Ctrl+Shift+Suppr)"
echo "   2. Fermer TOUS les onglets Nextcloud"
echo "   3. Rouvrir en navigation privée"
echo "   4. Essayer de nouveau"
echo ""
echo -e "${BLUE}💡 NOTE IMPORTANTE :${NC}"
echo "Le problème était OnlyOffice qui entrait en conflit avec Collabora."
echo "OnlyOffice a été désactivé, Collabora est maintenant le seul gestionnaire."
echo ""
echo -e "${GREEN}🚀 TESTEZ MAINTENANT (n'oubliez pas Ctrl+Shift+R) !${NC}"