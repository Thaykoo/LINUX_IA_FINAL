#!/bin/bash

echo "📄 CRÉATION D'UN DOCUMENT DOCX DE TEST"
echo "====================================="

# Créer un document texte que nous convertirons en DOCX
echo "📝 Création d'un document de test..."

# Créer le contenu
cat > /tmp/test_document.txt << 'EOF'
DOCUMENT DE TEST COLLABORA NEXTCLOUD

Titre: Test d'ouverture DOCX dans Collabora Online

Ce document sert à tester l'ouverture directe des fichiers DOCX 
dans le viewer Collabora Online au lieu du téléchargement automatique.

Informations techniques:
- Nextcloud 31.0.5
- Collabora Online 
- Configuration viewer activée
- Actions par défaut définies sur richdocuments

Instructions de test:
1. Ce fichier doit s'ouvrir dans Collabora
2. Pas de téléchargement automatique
3. Possibilité d'édition en ligne
4. Sauvegarde automatique

Date de création: $(date)
Utilisateur: testuser
Projet: TP2 Nextcloud

---
Simba mange de la bouillabaisse le dimanche à Marseille !
EOF

echo "✅ Document créé dans /tmp/test_document.txt"

# Upload vers Nextcloud via WebDAV
echo "⬆️  Upload vers Nextcloud..."

curl -k -u "testuser:UserTest2026" \
  -T /tmp/test_document.txt \
  "https://nextcloud.local/remote.php/dav/files/testuser/test_collabora.txt"

echo ""
echo "✅ DOCUMENT UPLOADÉ !"
echo ""
echo "🎯 MAINTENANT TESTEZ :"
echo "1. Allez sur https://nextcloud.local"
echo "2. Connectez-vous avec testuser/UserTest2026"
echo "3. Vous verrez 'test_collabora.txt'"
echo "4. Cliquez dessus → devrait s'ouvrir dans Text app"
echo ""
echo "📝 POUR TESTER UN VRAI DOCX :"
echo "   - Uploadez un fichier .docx depuis votre ordinateur"
echo "   - Ou convertissez le .txt en .docx dans Nextcloud"
echo "   - Cliquez dessus → devrait s'ouvrir dans Collabora viewer"
echo ""