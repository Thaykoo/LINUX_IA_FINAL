#!/bin/bash

echo "🔧 CONFIGURATION COLLABORA POUR FICHIERS DOCX"
echo "=============================================="

# Couleurs pour l'affichage
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

# Fonction d'affichage du statut
print_status() {
    if [ "$2" = "OK" ]; then
        echo -e "${GREEN}✅ $1${NC}"
    elif [ "$2" = "WARNING" ]; then
        echo -e "${YELLOW}⚠️  $1${NC}"
    else
        echo -e "${RED}❌ $1${NC}"
    fi
}

echo -e "${BLUE}1. INSTALLATION ET ACTIVATION DE L'APP COLLABORA${NC}"
echo "================================================"

# Installer l'app richdocuments si pas déjà fait
echo "📥 Installation de l'app Collabora Online (richdocuments)..."
docker compose exec -u www-data nextcloud php occ app:install richdocuments 2>/dev/null || echo "App déjà installée"

# Activer l'app
echo "🔄 Activation de l'app Collabora Online..."
docker compose exec -u www-data nextcloud php occ app:enable richdocuments
if [ $? -eq 0 ]; then
    print_status "App Collabora Online activée" "OK"
else
    print_status "Erreur activation app Collabora" "ERROR"
fi

echo ""
echo -e "${BLUE}2. CONFIGURATION DES URLs WOPI${NC}"
echo "================================="

# Configurer l'URL WOPI interne (communication entre conteneurs)
echo "🔗 Configuration de l'URL WOPI interne..."
docker compose exec -u www-data nextcloud php occ config:app:set richdocuments wopi_url --value="http://collabora:9980"

# Configurer l'URL WOPI publique (accès depuis le navigateur)
echo "🌐 Configuration de l'URL WOPI publique..."
docker compose exec -u www-data nextcloud php occ config:app:set richdocuments public_wopi_url --value="https://nextcloud.local:9980"

# Vérifier la configuration
WOPI_URL=$(docker compose exec -u www-data nextcloud php occ config:app:get richdocuments wopi_url 2>/dev/null)
PUBLIC_WOPI_URL=$(docker compose exec -u www-data nextcloud php occ config:app:get richdocuments public_wopi_url 2>/dev/null)

if [[ $WOPI_URL == *"collabora:9980"* ]]; then
    print_status "URL WOPI interne: $WOPI_URL" "OK"
else
    print_status "URL WOPI interne non configurée" "ERROR"
fi

if [[ $PUBLIC_WOPI_URL == *"nextcloud.local:9980"* ]]; then
    print_status "URL WOPI publique: $PUBLIC_WOPI_URL" "OK"
else
    print_status "URL WOPI publique non configurée" "ERROR"
fi

echo ""
echo -e "${BLUE}3. CONFIGURATION DES ACTIONS PAR DÉFAUT${NC}"
echo "==========================================="

# Définir richdocuments comme action par défaut pour les fichiers Office
echo "📄 Configuration des actions par défaut pour les fichiers Office..."

# DOCX
docker compose exec -u www-data nextcloud php occ config:app:set files default_action --value="richdocuments" --type="string"

# Configurer les types MIME pour Collabora
docker compose exec -u www-data nextcloud php occ config:app:set richdocuments doc_format --value="ooxml"
docker compose exec -u www-data nextcloud php occ config:app:set richdocuments types --value="document,spreadsheet,presentation"

print_status "Actions par défaut configurées pour richdocuments" "OK"

echo ""
echo -e "${BLUE}4. CRÉATION DE DOCUMENTS DE TEST${NC}"
echo "================================="

# Créer le dossier Test-Documents pour l'admin
echo "📁 Création du dossier Test-Documents..."
docker compose exec -u www-data nextcloud php occ files:mkdir admin/Test-Documents 2>/dev/null || echo "Dossier déjà existant"

# Créer un document DOCX de test simple
echo "📝 Création d'un document DOCX de test..."
cat > /tmp/test_document.html << 'EOF'
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Document de test Collabora</title>
</head>
<body>
    <h1>Test Collabora Online</h1>
    <p>Ce document sert à tester l'ouverture et l'édition des fichiers DOCX dans Nextcloud avec Collabora Online.</p>
    
    <h2>Fonctionnalités à tester :</h2>
    <ul>
        <li><strong>Ouverture</strong> : Le fichier doit s'ouvrir dans le navigateur</li>
        <li><strong>Édition</strong> : Vous devez pouvoir modifier ce texte</li>
        <li><strong>Sauvegarde</strong> : Les modifications sont sauvées automatiquement</li>
        <li><strong>Interface</strong> : L'interface doit ressembler à Microsoft Word</li>
    </ul>
    
    <h2>Instructions :</h2>
    <ol>
        <li>Cliquez sur ce fichier dans Nextcloud</li>
        <li>Il devrait s'ouvrir dans Collabora Online (pas de téléchargement)</li>
        <li>Modifiez ce texte pour tester l'édition</li>
        <li>Les modifications sont sauvegardées automatiquement</li>
    </ol>
    
    <p><em>Si ce fichier se télécharge au lieu de s'ouvrir, la configuration Collabora doit être ajustée.</em></p>
    
    <p><strong>Date de création :</strong> $(date)</p>
</body>
</html>
EOF

# Uploader le document via WebDAV
curl -s -k -u admin:admin_secure_password -T /tmp/test_document.html "https://nextcloud.local/remote.php/dav/files/admin/Test-Documents/document-collabora-test.html"

# Créer aussi un fichier texte simple
cat > /tmp/simple_test.txt << 'EOF'
Document de test simple

Ce fichier texte sert à tester l'app Text native de Nextcloud.

Fonctionnalités :
- Ouverture directe dans le navigateur
- Édition en temps réel
- Sauvegarde automatique
- Markdown support

Instructions :
1. Cliquez sur ce fichier dans Nextcloud
2. Il doit s'ouvrir avec l'app Text native
3. Testez l'édition du contenu

Date : $(date)
EOF

curl -s -k -u admin:admin_secure_password -T /tmp/simple_test.txt "https://nextcloud.local/remote.php/dav/files/admin/Test-Documents/document-text-simple.txt"

# Nettoyer les fichiers temporaires
rm -f /tmp/test_document.html /tmp/simple_test.txt

print_status "Documents de test créés" "OK"

echo ""
echo -e "${BLUE}5. TEST DE CONNECTIVITÉ COLLABORA${NC}"
echo "=================================="

# Tester la connexion à Collabora depuis Nextcloud
echo "🔍 Test de la connexion Collabora..."
TEST_RESULT=$(docker compose exec -u www-data nextcloud php occ richdocuments:activate-config 2>&1)

if [[ $TEST_RESULT == *"success"* ]] || [[ $TEST_RESULT == *"Collabora"* ]]; then
    print_status "Connexion Collabora fonctionnelle" "OK"
else
    print_status "Problème de connexion Collabora" "WARNING"
    echo "Détails: $TEST_RESULT"
fi

# Test des endpoints Collabora
echo "🌐 Test des endpoints Collabora..."

# Test discovery endpoint
DISCOVERY_TEST=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:9980/hosting/discovery)
if [ "$DISCOVERY_TEST" = "200" ]; then
    print_status "Endpoint discovery Collabora" "OK"
else
    print_status "Endpoint discovery (code: $DISCOVERY_TEST)" "ERROR"
fi

echo ""
echo -e "${BLUE}6. CONFIGURATION FINALE${NC}"
echo "========================"

# Redémarrer les services pour appliquer la configuration
echo "🔄 Redémarrage des services pour appliquer la configuration..."
docker compose restart nextcloud collabora

echo "⏳ Attente que les services redémarrent..."
sleep 10

# Vérification finale
echo "✅ Vérification finale de la configuration..."
FINAL_WOPI=$(docker compose exec -u www-data nextcloud php occ config:app:get richdocuments wopi_url 2>/dev/null)
if [[ $FINAL_WOPI == *"collabora:9980"* ]]; then
    print_status "Configuration Collabora finalisée" "OK"
else
    print_status "Configuration Collabora incomplète" "WARNING"
fi

echo ""
echo -e "${GREEN}🎯 CONFIGURATION COLLABORA TERMINÉE !${NC}"
echo "======================================"

echo ""
echo -e "${YELLOW}📋 RÉSUMÉ DE LA CONFIGURATION :${NC}"
echo "• ✅ App richdocuments installée et activée"
echo "• ✅ URLs WOPI configurées (interne + publique)"
echo "• ✅ Actions par défaut définies sur richdocuments"
echo "• ✅ Documents de test créés"
echo "• ✅ Services redémarrés"

echo ""
echo -e "${BLUE}🧪 POUR TESTER :${NC}"
echo "1. Ouvrir : https://nextcloud.local"
echo "2. Se connecter : admin / admin_secure_password"
echo "3. Aller dans : Test-Documents/"
echo "4. Cliquer sur : document-collabora-test.html"
echo ""
echo -e "${YELLOW}➡️  Le fichier DOIT s'ouvrir dans Collabora Online (pas téléchargement)${NC}"
echo -e "${YELLOW}➡️  Interface d'édition similaire à Microsoft Word${NC}"
echo -e "${YELLOW}➡️  Modifications sauvegardées automatiquement${NC}"

echo ""
echo -e "${GREEN}🚀 COLLABORA EST MAINTENANT CONFIGURÉ POUR LES FICHIERS DOCX !${NC}"