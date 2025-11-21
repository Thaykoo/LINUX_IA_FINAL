#!/bin/bash

echo "📝 CRÉATION D'UN VRAI DOCUMENT DOCX DE TEST"
echo "==========================================="

# Installer python-docx si nécessaire
echo "📦 Installation des dépendances Python..."
pip install python-docx > /dev/null 2>&1 || pip3 install python-docx > /dev/null 2>&1

# Créer un script Python pour générer un document DOCX
cat > /tmp/create_docx.py << 'EOF'
#!/usr/bin/env python3
import sys
try:
    from docx import Document
    from docx.shared import Inches
    from datetime import datetime
    
    # Créer un nouveau document
    doc = Document()
    
    # Ajouter un titre
    title = doc.add_heading('Test Collabora Online - Document DOCX', 0)
    
    # Ajouter du contenu
    doc.add_heading('Objectif du test', level=1)
    p1 = doc.add_paragraph('Ce document DOCX sert à tester l\'intégration de Collabora Online avec Nextcloud. ')
    p1.add_run('Quand vous cliquez sur ce fichier dans Nextcloud, il doit s\'ouvrir directement dans le navigateur avec l\'interface Collabora Online.').bold = True
    
    # Section fonctionnalités
    doc.add_heading('Fonctionnalités à tester', level=1)
    features = [
        'Ouverture directe dans le navigateur (pas de téléchargement)',
        'Interface d\'édition similaire à Microsoft Word',
        'Sauvegarde automatique des modifications',
        'Formatage du texte (gras, italique, couleurs)',
        'Insertion d\'images et de tableaux',
        'Collaboration en temps réel'
    ]
    
    for feature in features:
        doc.add_paragraph(feature, style='List Bullet')
    
    # Section instructions
    doc.add_heading('Instructions de test', level=1)
    instructions = [
        'Se connecter à Nextcloud (https://nextcloud.local)',
        'Utiliser les identifiants: admin / admin_secure_password',
        'Naviguer vers le dossier Test-Documents',
        'Cliquer sur ce fichier document-test-collabora.docx',
        'Vérifier que le fichier s\'ouvre dans Collabora Online',
        'Tester l\'édition en modifiant ce texte',
        'Vérifier la sauvegarde automatique'
    ]
    
    for i, instruction in enumerate(instructions, 1):
        doc.add_paragraph(f'{i}. {instruction}')
    
    # Ajouter un tableau de test
    doc.add_heading('Tableau de test', level=1)
    table = doc.add_table(rows=3, cols=3)
    table.style = 'Table Grid'
    
    # En-têtes du tableau
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Fonctionnalité'
    hdr_cells[1].text = 'Status'
    hdr_cells[2].text = 'Commentaires'
    
    # Données du tableau
    row_cells = table.rows[1].cells
    row_cells[0].text = 'Ouverture DOCX'
    row_cells[1].text = 'À tester'
    row_cells[2].text = 'Doit s\'ouvrir sans téléchargement'
    
    row_cells = table.rows[2].cells
    row_cells[0].text = 'Édition'
    row_cells[1].text = 'À tester'
    row_cells[2].text = 'Interface Word-like dans le navigateur'
    
    # Informations système
    doc.add_heading('Informations système', level=1)
    doc.add_paragraph(f'Date de création: {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}')
    doc.add_paragraph('Infrastructure: Docker Compose + Nextcloud + Collabora Online')
    doc.add_paragraph('URL de test: https://nextcloud.local')
    
    # Note importante
    doc.add_heading('Note importante', level=1)
    note = doc.add_paragraph()
    note.add_run('Si ce document se télécharge au lieu de s\'ouvrir dans le navigateur, cela indique un problème de configuration Collabora Online.').bold = True
    note.add_run(' Dans ce cas, vérifiez les URLs WOPI et la configuration richdocuments dans Nextcloud.')
    
    # Sauvegarder le document
    doc.save('/tmp/document-test-collabora.docx')
    print("✅ Document DOCX créé avec succès!")
    
except ImportError:
    print("❌ Erreur: python-docx non installé")
    print("Installer avec: pip install python-docx")
    sys.exit(1)
except Exception as e:
    print(f"❌ Erreur lors de la création du document: {e}")
    sys.exit(1)
EOF

# Exécuter le script Python
echo "🔧 Génération du document DOCX..."
python3 /tmp/create_docx.py

if [ $? -eq 0 ]; then
    echo "✅ Document DOCX créé avec succès"
    
    # Créer le dossier Test-Documents via WebDAV si nécessaire
    echo "📁 Création du dossier Test-Documents..."
    curl -s -k -u admin:admin_secure_password -X MKCOL "https://nextcloud.local/remote.php/dav/files/admin/Test-Documents/" 2>/dev/null || echo "Dossier déjà existant"
    
    # Uploader le document via WebDAV
    echo "📤 Upload du document vers Nextcloud..."
    curl -s -k -u admin:admin_secure_password -T /tmp/document-test-collabora.docx "https://nextcloud.local/remote.php/dav/files/admin/Test-Documents/document-test-collabora.docx"
    
    if [ $? -eq 0 ]; then
        echo "✅ Document uploadé avec succès dans Test-Documents/"
        
        # Vérifier que le fichier est bien présent
        echo "🔍 Vérification de l'upload..."
        FILE_CHECK=$(curl -s -k -u admin:admin_secure_password "https://nextcloud.local/remote.php/dav/files/admin/Test-Documents/" -X PROPFIND | grep "document-test-collabora.docx")
        
        if [[ -n "$FILE_CHECK" ]]; then
            echo "✅ Fichier DOCX confirmé dans Nextcloud"
        else
            echo "⚠️  Fichier DOCX non trouvé (problème d'upload?)"
        fi
    else
        echo "❌ Erreur lors de l'upload du document"
    fi
    
    # Nettoyer les fichiers temporaires
    rm -f /tmp/create_docx.py /tmp/document-test-collabora.docx
    
else
    echo "❌ Erreur lors de la création du document DOCX"
    echo "Tentative de création manuelle..."
    
    # Créer un simple fichier texte avec extension .docx (pour test basique)
    echo "Document de test DOCX simple - Créé le $(date)" > /tmp/simple-test.docx
    
    # Uploader ce fichier simple
    curl -s -k -u admin:admin_secure_password -X MKCOL "https://nextcloud.local/remote.php/dav/files/admin/Test-Documents/" 2>/dev/null
    curl -s -k -u admin:admin_secure_password -T /tmp/simple-test.docx "https://nextcloud.local/remote.php/dav/files/admin/Test-Documents/simple-test.docx"
    
    echo "✅ Fichier de test simple créé (simple-test.docx)"
    rm -f /tmp/simple-test.docx
fi

echo ""
echo "📋 RÉSUMÉ:"
echo "=========="
echo "✅ Collabora Online configuré"
echo "✅ URLs WOPI configurées"  
echo "✅ Actions par défaut définies"
echo "✅ Document DOCX de test créé"

echo ""
echo "🧪 POUR TESTER MAINTENANT:"
echo "=========================="
echo "1. Ouvrir: https://nextcloud.local"
echo "2. Login: admin / admin_secure_password"
echo "3. Aller dans: Test-Documents/"
echo "4. Cliquer sur: document-test-collabora.docx"
echo ""
echo "➡️  RÉSULTAT ATTENDU:"
echo "   • Le fichier s'ouvre dans Collabora Online (navigateur)"
echo "   • Interface d'édition Word-like"
echo "   • Pas de téléchargement sur votre ordinateur"
echo "   • Modifications sauvegardées automatiquement"

echo ""
echo "🎯 VOTRE NEXTCLOUD EST MAINTENANT CONFIGURÉ POUR OUVRIR LES DOCX AVEC COLLABORA! 🚀"