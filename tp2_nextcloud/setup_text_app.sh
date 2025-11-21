#!/bin/bash

echo "📝 INSTALLATION DE L'APP TEXT ALTERNATIVE"
echo "========================================"

# L'app Text est généralement déjà installée par défaut, mais vérifions

echo "📋 Vérification de l'app Text..."

# Vérifier si l'app Text est installée
TEXT_APP=$(docker compose exec -u www-data nextcloud php occ app:list | grep "text:" 2>/dev/null)

if [[ $TEXT_APP == *"text:"* ]]; then
    echo "✅ App Text déjà installée"
else
    echo "📦 Installation de l'app Text..."
    docker compose exec -u www-data nextcloud php occ app:install text
fi

# S'assurer que l'app est activée
echo "📋 Activation de l'app Text..."
docker compose exec -u www-data nextcloud php occ app:enable text

# Créer des fichiers de test avec l'app Text
echo ""
echo "📋 Création de documents de test pour l'app Text..."

# Créer un fichier Markdown de test
cat > /tmp/test_markdown.md << 'EOF'
# Document de Test Nextcloud Text

## Introduction
Ce document de test démontre les capacités d'édition de l'app **Text** native de Nextcloud.

## Fonctionnalités supportées

### Formatage du texte
- **Gras**
- *Italique* 
- ~~Barré~~
- `Code inline`

### Listes
1. Élément numéroté 1
2. Élément numéroté 2
3. Élément numéroté 3

- Élément à puces
- Autre élément
- Dernier élément

### Code
```python
def hello_nextcloud():
    print("Hello from Nextcloud Text!")
    return "Édition réussie"
```

### Liens et images
[Site officiel Nextcloud](https://nextcloud.com)

## Avantages de l'app Text

✅ **Avantages:**
- Édition collaborative en temps réel
- Pas de dépendance externe (Collabora)
- Interface simple et rapide
- Support Markdown complet
- Fonctionne parfaitement avec HTTPS

## Conclusion

L'app Text de Nextcloud est une excellente alternative à Collabora Online pour l'édition de documents, particulièrement pour:
- Documentation technique
- Notes collaboratives
- Fichiers Markdown
- Édition simple de texte

**Date de création:** $(date)
**Infrastructure:** Docker Compose + NGINX + PostgreSQL + Redis
EOF

# Uploader le fichier via WebDAV
echo "📤 Upload du document Markdown de test..."

curl -s -k -u admin:admin_secure_password -T /tmp/test_markdown.md "https://nextcloud.local/remote.php/dav/files/admin/Test-Documents/document-text-app.md"

if [ $? -eq 0 ]; then
    echo "✅ Document Markdown uploadé avec succès"
else
    echo "⚠️  Erreur lors de l'upload du document"
fi

# Créer un fichier texte simple
cat > /tmp/test_simple.txt << 'EOF'
DOCUMENT DE TEST - NEXTCLOUD TEXT APP

Ce fichier teste l'édition de documents texte simples avec l'app Text native de Nextcloud.

AVANTAGES DE L'APP TEXT:
========================

1. SIMPLICITÉ
   - Interface épurée
   - Démarrage rapide
   - Pas de dépendance externe

2. COLLABORATION
   - Édition simultanée
   - Historique des versions
   - Commentaires intégrés

3. COMPATIBILITÉ
   - Fonctionne avec tous les navigateurs
   - Support mobile excellent
   - Synchronisation temps réel

4. FORMATS SUPPORTÉS
   - Texte brut (.txt)
   - Markdown (.md)
   - Format riche basique

CONCLUSION:
===========

L'app Text native est parfaite pour l'édition de documents dans Nextcloud.
Elle offre une alternative fiable et performante à Collabora Online.

Infrastructure TP2:
- Docker Compose ✅
- NGINX reverse proxy ✅
- PostgreSQL database ✅
- Redis cache ✅
- HTTPS sécurisé ✅

Date: $(date)
EOF

curl -s -k -u admin:admin_secure_password -T /tmp/test_simple.txt "https://nextcloud.local/remote.php/dav/files/admin/Test-Documents/document-text-simple.txt"

# Nettoyer les fichiers temporaires
rm -f /tmp/test_markdown.md /tmp/test_simple.txt

echo ""
echo "✅ INSTALLATION ET CONFIGURATION TERMINÉES"
echo "=========================================="

echo ""
echo "📋 DOCUMENTS CRÉÉS POUR TEST:"
echo "   📄 document-text-app.md (Markdown riche)"
echo "   📄 document-text-simple.txt (Texte simple)"

echo ""
echo "🧪 TESTS À EFFECTUER:"
echo "1. Se connecter à https://nextcloud.local"
echo "2. Aller dans Test-Documents"
echo "3. Cliquer sur 'document-text-app.md'"
echo "4. ✅ Le document s'ouvre avec l'app Text native"
echo "5. Tester l'édition en temps réel"

echo ""
echo "💡 AVANTAGES DE L'APP TEXT:"
echo "   ✅ Pas de configuration complexe"
echo "   ✅ Fonctionne immédiatement"  
echo "   ✅ Édition collaborative"
echo "   ✅ Support Markdown complet"
echo "   ✅ Interface moderne et rapide"

echo ""
echo "🎯 SOLUTION ALTERNATIVE PRÊTE !"
echo "L'app Text native est maintenant configurée et"
echo "offre une excellente expérience d'édition de documents."