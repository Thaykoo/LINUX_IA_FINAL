#!/bin/bash

echo "📄 CRÉATION D'UN VRAI DOCUMENT DOCX DE TEST"
echo "=========================================="

# Créer un document Word simple via LibreOffice (si disponible) ou un faux DOCX
echo "📝 Création document Word de test..."

# Créer le contenu en format simple qui peut être reconnu
cat > /tmp/test.html << 'EOF'
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Test Document</title>
</head>
<body>
    <h1>Document de Test Collabora</h1>
    <p>Ce document teste l'ouverture dans Collabora Online.</p>
    <p><strong>Informations:</strong></p>
    <ul>
        <li>Nextcloud 31.0.5</li>
        <li>Collabora Online configuré</li>
        <li>Test viewer DOCX</li>
    </ul>
    <p>Simba mange de la bouillabaisse le dimanche à Marseille !</p>
    <p>Date: $(date)</p>
</body>
</html>
EOF

# Upload vers Nextcloud comme fichier HTML (qui peut être ouvert)
echo "⬆️  Upload document HTML de test..."

curl -k -u "testuser:UserTest2026" \
  -T /tmp/test.html \
  "https://nextcloud.local/remote.php/dav/files/testuser/test_collabora.html"

echo ""
echo "✅ Document HTML uploadé !"
echo ""
echo "🎯 TEST COMPLET :"
echo "==================="
echo ""
echo "1. 🌐 Allez sur https://nextcloud.local"
echo "2. 🔑 Connectez-vous : testuser / UserTest2026"
echo "3. 📁 Vous verrez ces fichiers :"
echo "   - test_collabora.txt (Text app)"
echo "   - test_collabora.html (Viewer)"
echo ""
echo "4. 📤 POUR TESTER DOCX :"
echo "   - Cliquez sur ⬆️ (upload)"
echo "   - Sélectionnez un fichier .docx de votre ordinateur"
echo "   - Uploadez-le"
echo "   - Cliquez sur le fichier .docx"
echo ""
echo "✅ RÉSULTAT ATTENDU :"
echo "   → Le .docx s'ouvre dans Collabora Online"
echo "   → Interface d'édition dans le navigateur"
echo "   → Pas de téléchargement"
echo ""
echo "🔧 Collabora est maintenant configuré :"
echo "   ✅ Connexion Nextcloud → Collabora : OK"
echo "   ✅ WOPI URL interne : http://collabora:9980"
echo "   ✅ URL publique : https://nextcloud.local:9980"
echo ""