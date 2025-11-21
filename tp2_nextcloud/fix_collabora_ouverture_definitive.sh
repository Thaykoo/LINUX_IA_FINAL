#!/bin/bash

echo "🔧 CORRECTION DÉFINITIVE COLLABORA - PROBLÈME TÉLÉCHARGEMENT"
echo "============================================================"

# Couleurs
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}1. SUPPRESSION CONFIGURATION PROBLÉMATIQUE${NC}"
echo "============================================="

# Supprimer toute la configuration richdocuments pour repartir à zéro
echo "🗑️  Suppression configuration existante..."
docker compose exec -u www-data nextcloud php occ config:app:delete richdocuments wopi_url 2>/dev/null || true
docker compose exec -u www-data nextcloud php occ config:app:delete richdocuments public_wopi_url 2>/dev/null || true
docker compose exec -u www-data nextcloud php occ config:app:delete richdocuments disable_certificate_verification 2>/dev/null || true

echo -e "${GREEN}✅ Configuration supprimée${NC}"

echo ""
echo -e "${BLUE}2. CONFIGURATION CORRECTE COLLABORA${NC}"
echo "================================="

# Configuration interne (Nextcloud vers Collabora)
echo "🔗 Configuration URL interne..."
docker compose exec -u www-data nextcloud php occ config:app:set richdocuments wopi_url --value="http://collabora:9980"

# Configuration publique (navigateur vers Collabora via proxy NGINX)
echo "🌐 Configuration URL publique via proxy..."
docker compose exec -u www-data nextcloud php occ config:app:set richdocuments public_wopi_url --value="https://nextcloud.local"

# Désactiver la vérification SSL pour éviter les problèmes
echo "🔓 Désactivation vérification SSL..."
docker compose exec -u www-data nextcloud php occ config:app:set richdocuments disable_certificate_verification --value="yes"

# Forcer le mode de découverte automatique
echo "🔍 Configuration découverte automatique..."
docker compose exec -u www-data nextcloud php occ config:app:set richdocuments wopi_allowlist --value=""

echo -e "${GREEN}✅ Configuration de base terminée${NC}"

echo ""
echo -e "${BLUE}3. CONFIGURATION AVANCÉE POUR FORCER L'OUVERTURE${NC}"
echo "==============================================="

# Configurer les types MIME pour forcer l'ouverture avec richdocuments
echo "📄 Configuration types MIME..."
docker compose exec -u www-data nextcloud php occ config:app:set richdocuments doc_format --value="ooxml"
docker compose exec -u www-data nextcloud php occ config:app:set richdocuments types --value="document,spreadsheet,presentation"

# Forcer richdocuments comme action par défaut pour TOUS les types Office
echo "⚙️  Configuration actions par défaut..."
docker compose exec -u www-data nextcloud php occ config:app:set files default_action --value="richdocuments"

# Configuration pour forcer l'ouverture des DOCX avec Collabora
echo "🎯 Configuration spécifique DOCX..."
docker compose exec -u www-data nextcloud php occ config:system:set default_document_action --value="richdocuments"

echo -e "${GREEN}✅ Configuration avancée terminée${NC}"

echo ""
echo -e "${BLUE}4. REDÉMARRAGE SERVICES${NC}"
echo "======================"

echo "🔄 Redémarrage Collabora et Nextcloud..."
docker compose restart collabora nextcloud

echo "⏳ Attente redémarrage (15 secondes)..."
sleep 15

echo -e "${GREEN}✅ Services redémarrés${NC}"

echo ""
echo -e "${BLUE}5. TEST DE LA CONFIGURATION${NC}"
echo "=========================="

echo "🧪 Test de la configuration finale..."
TEST_RESULT=$(docker compose exec -u www-data nextcloud php occ richdocuments:activate-config 2>&1)

if echo "$TEST_RESULT" | grep -q "Detected WOPI server"; then
    echo -e "${GREEN}✅ Configuration Collabora validée${NC}"
    echo -e "${GREEN}✅ Connexion Nextcloud ↔ Collabora fonctionnelle${NC}"
else
    echo -e "${YELLOW}⚠️  Configuration partiellement fonctionnelle${NC}"
fi

# Test des endpoints
echo "🔍 Test endpoints proxy..."
DISCOVERY_TEST=$(curl -s -o /dev/null -w "%{http_code}" -k https://nextcloud.local/hosting/discovery)
if [ "$DISCOVERY_TEST" = "200" ]; then
    echo -e "${GREEN}✅ Endpoint discovery accessible${NC}"
else
    echo -e "${RED}❌ Problème endpoint discovery (code: $DISCOVERY_TEST)${NC}"
fi

echo ""
echo -e "${BLUE}6. VÉRIFICATION FICHIERS DE TEST${NC}"
echo "================================"

# Créer un nouveau document DOCX de test simple
echo "📝 Création nouveau document test..."
echo "TEST COLLABORA OUVERTURE DIRECTE

Ce document DOIT s'ouvrir dans Collabora Online.
Si il se télécharge, il y a encore un problème.

Date: $(date)
" > /tmp/test-ouverture-collabora.docx

# Upload du document
curl -s -k -u admin:admin_secure_password -T /tmp/test-ouverture-collabora.docx "https://nextcloud.local/remote.php/dav/files/admin/Test-Documents/test-ouverture-collabora.docx"

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Nouveau document de test créé${NC}"
else
    echo -e "${YELLOW}⚠️  Problème upload document${NC}"
fi

rm -f /tmp/test-ouverture-collabora.docx

echo ""
echo -e "${GREEN}🎯 CORRECTION TERMINÉE !${NC}"
echo "======================="

echo ""
echo -e "${YELLOW}📋 INSTRUCTIONS DE TEST FINAL :${NC}"
echo ""
echo "1️⃣  Ouvrir : ${BLUE}https://nextcloud.local${NC}"
echo "2️⃣  Login : ${YELLOW}admin${NC} / ${YELLOW}admin_secure_password${NC}"
echo "3️⃣  Aller dans : ${BLUE}Test-Documents${NC}"
echo "4️⃣  Cliquer sur : ${GREEN}test-ouverture-collabora.docx${NC}"
echo ""
echo -e "${GREEN}✅ RÉSULTAT ATTENDU :${NC}"
echo "   • Le fichier s'ouvre dans le navigateur"
echo "   • Interface Collabora Online visible" 
echo "   • PAS de téléchargement"
echo ""
echo -e "${RED}❌ SI ÇA TÉLÉCHARGE ENCORE :${NC}"
echo "   • Vider le cache du navigateur (Ctrl+Shift+R)"
echo "   • Essayer en navigation privée"
echo "   • Redémarrer : docker compose restart"

echo ""
echo -e "${BLUE}🚀 TESTEZ MAINTENANT DANS VOTRE NAVIGATEUR !${NC}"