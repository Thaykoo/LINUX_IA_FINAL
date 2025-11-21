#!/bin/bash

echo "👤 CONFIGURATION UTILISATEUR TESTUSER"
echo "===================================="

USER="testuser"
PASSWORD="UserTest2026"

echo "📋 Utilisateur configuré: $USER"

# 1. Créer le dossier Test-Documents pour testuser
echo "📁 Création du dossier Test-Documents pour $USER..."

# Créer le dossier via WebDAV
curl -s -k -u $USER:$PASSWORD -X MKCOL "https://nextcloud.local/remote.php/dav/files/$USER/Test-Documents/"

if [ $? -eq 0 ]; then
    echo "✅ Dossier Test-Documents créé/existe pour $USER"
else
    echo "⚠️  Dossier peut-être déjà existant"
fi

# 2. Copier les documents de test depuis le dossier admin
echo "📄 Copie des documents de test..."

# Télécharger et re-uploader les documents depuis admin vers testuser
curl -s -k -u admin:admin_secure_password "https://nextcloud.local/remote.php/dav/files/admin/Test-Documents/document-text-app.md" \
| curl -s -k -u $USER:$PASSWORD -T - "https://nextcloud.local/remote.php/dav/files/$USER/Test-Documents/document-text-app.md"

curl -s -k -u admin:admin_secure_password "https://nextcloud.local/remote.php/dav/files/admin/Test-Documents/document-collabora-test.docx" \
| curl -s -k -u $USER:$PASSWORD -T - "https://nextcloud.local/remote.php/dav/files/$USER/Test-Documents/document-collabora-test.docx"

curl -s -k -u admin:admin_secure_password "https://nextcloud.local/remote.php/dav/files/admin/Test-Documents/document-text-simple.txt" \
| curl -s -k -u $USER:$PASSWORD -T - "https://nextcloud.local/remote.php/dav/files/$USER/Test-Documents/document-text-simple.txt"

# 3. Créer un document spécifique pour testuser
cat > /tmp/welcome_testuser.md << 'EOF'
# Bienvenue testuser !

## Votre compte Nextcloud

Vous êtes maintenant connecté avec le compte **testuser**.

### Informations du compte
- **Utilisateur** : testuser
- **Mot de passe** : UserTest2026
- **Infrastructure** : TP2 Nextcloud + Docker Compose

### Documents disponibles

Ce dossier `Test-Documents` contient plusieurs fichiers pour tester :

1. **document-text-app.md** - Document Markdown riche
2. **document-text-simple.txt** - Fichier texte simple  
3. **document-collabora-test.docx** - Document Word
4. **welcome_testuser.md** - Ce fichier de bienvenue

### Fonctionnalités testables

#### ✅ App Text Native (recommandée)
- Cliquez sur les fichiers .md ou .txt
- Édition collaborative en temps réel
- Interface moderne et rapide

#### ✅ OnlyOffice (pour documents Office)
- Cliquez sur les fichiers .docx
- Suite bureautique complète
- Compatible Microsoft Office

### Intégration avec RAG/LLM

Ce compte est configuré pour l'intégration TP1 + TP2 :
- Les documents de ce dossier peuvent être utilisés par le système RAG
- Le script `demo_integration.py` utilise ces identifiants
- Connexion automatique entre Nextcloud et LLM

### Infrastructure TP2

Votre environnement Nextcloud est hébergé sur :
- **Docker Compose** avec 5 services
- **NGINX** reverse proxy + HTTPS
- **PostgreSQL** + **Redis** optimisés
- **Certificats SSL** sécurisés

**Bonne utilisation ! 🚀**

Date de création: $(date)
EOF

# Uploader le document de bienvenue
curl -s -k -u $USER:$PASSWORD -T /tmp/welcome_testuser.md "https://nextcloud.local/remote.php/dav/files/$USER/Test-Documents/welcome_testuser.md"

# Nettoyer
rm -f /tmp/welcome_testuser.md

echo ""
echo "✅ CONFIGURATION TESTUSER TERMINÉE"
echo "================================="

# Vérifier les fichiers créés
echo ""
echo "📋 Fichiers dans le dossier testuser/Test-Documents:"
curl -s -k -u $USER:$PASSWORD "https://nextcloud.local/remote.php/dav/files/$USER/Test-Documents/" -X PROPFIND | grep -o 'document-[^<]*\.\(md\|txt\|docx\)' | sort -u
curl -s -k -u $USER:$PASSWORD "https://nextcloud.local/remote.php/dav/files/$USER/Test-Documents/" -X PROPFIND | grep -o 'welcome_testuser\.md'

echo ""
echo "🧪 TESTS AVEC TESTUSER:"
echo "1. Ouvrir: https://nextcloud.local"
echo "2. Login: testuser / UserTest2026"
echo "3. Aller dans: Test-Documents"
echo "4. Tester l'ouverture des documents"

echo ""
echo "🔗 INTÉGRATION TP1+TP2:"
echo "Le script demo_integration.py est maintenant compatible"
echo "avec ce compte pour l'intégration RAG + Nextcloud"