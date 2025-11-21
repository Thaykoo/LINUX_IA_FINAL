#!/usr/bin/env python3
"""
Script pour tester la création et l'ouverture de documents Office dans Nextcloud
"""

import requests
import json
import time
from urllib3 import disable_warnings
from urllib3.exceptions import InsecureRequestWarning
from io import BytesIO
import base64

# Désactiver les warnings SSL
disable_warnings(InsecureRequestWarning)

def create_test_document():
    """Crée un document Word simple pour les tests"""
    try:
        from docx import Document
        
        # Créer un nouveau document
        doc = Document()
        doc.add_heading('Document de Test Nextcloud Office', 0)
        
        paragraph = doc.add_paragraph('Ce document a été créé pour tester l\'intégration entre Nextcloud et Collabora Online.')
        
        doc.add_heading('Fonctionnalités testées:', level=1)
        doc.add_paragraph('• Création de documents .docx')
        doc.add_paragraph('• Upload vers Nextcloud')
        doc.add_paragraph('• Ouverture avec Collabora Online')
        
        doc.add_heading('Configuration:', level=1)
        doc.add_paragraph('Infrastructure: Docker Compose avec NGINX reverse proxy')
        doc.add_paragraph('Base de données: PostgreSQL')
        doc.add_paragraph('Cache: Redis')
        doc.add_paragraph('Suite Office: Collabora Online')
        
        # Sauvegarder en mémoire
        docx_io = BytesIO()
        doc.save(docx_io)
        docx_io.seek(0)
        
        return docx_io.getvalue()
    
    except ImportError:
        print("❌ Module python-docx non installé. Installation...")
        import subprocess
        subprocess.check_call(['pip', 'install', 'python-docx'])
        return create_test_document()

def create_simple_text_file():
    """Crée un fichier texte simple"""
    content = """# Document de Test Nextcloud

Ce fichier de test permet de vérifier que Nextcloud peut:

## Fonctionnalités de base
- Créer et éditer des fichiers
- Synchroniser avec le client desktop
- Partager des fichiers

## Intégration Office
- Ouvrir des documents Word (.docx)
- Éditer en ligne avec Collabora
- Sauvegarder automatiquement

## Configuration technique
- Infrastructure: Docker Compose
- Reverse proxy: NGINX avec HTTPS
- Base de données: PostgreSQL 15
- Cache: Redis
- Suite bureautique: Collabora Online

Date de création: {}
""".format(time.strftime('%Y-%m-%d %H:%M:%S'))
    
    return content.encode('utf-8')

def test_nextcloud_upload():
    """Test l'upload de fichiers vers Nextcloud"""
    print("📤 Test d'upload de fichiers vers Nextcloud")
    print("=" * 50)
    
    base_url = "https://nextcloud.local"
    username = "admin"
    password = "admin_secure_password"
    
    session = requests.Session()
    session.verify = False
    session.auth = (username, password)
    
    try:
        # 1. Créer un dossier de test
        folder_url = f"{base_url}/remote.php/dav/files/{username}/Test-Documents/"
        response = session.request('MKCOL', folder_url)
        if response.status_code in [201, 405]:  # 201 = créé, 405 = existe déjà
            print("✅ Dossier Test-Documents créé/existe")
        else:
            print(f"⚠️  Erreur création dossier: {response.status_code}")
        
        # 2. Upload fichier texte
        text_content = create_simple_text_file()
        text_url = f"{base_url}/remote.php/dav/files/{username}/Test-Documents/document-test.md"
        
        response = session.put(text_url, data=text_content, headers={
            'Content-Type': 'text/plain'
        })
        
        if response.status_code in [201, 204]:
            print("✅ Fichier Markdown uploadé avec succès")
        else:
            print(f"❌ Erreur upload Markdown: {response.status_code}")
        
        # 3. Upload document Word
        try:
            docx_content = create_test_document()
            docx_url = f"{base_url}/remote.php/dav/files/{username}/Test-Documents/document-test.docx"
            
            response = session.put(docx_url, data=docx_content, headers={
                'Content-Type': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
            })
            
            if response.status_code in [201, 204]:
                print("✅ Fichier Word (.docx) uploadé avec succès")
            else:
                print(f"❌ Erreur upload Word: {response.status_code}")
                
        except Exception as e:
            print(f"⚠️  Erreur création document Word: {e}")
        
        # 4. Lister les fichiers uploadés
        list_url = f"{base_url}/remote.php/dav/files/{username}/Test-Documents/"
        response = session.request('PROPFIND', list_url, headers={
            'Depth': '1'
        })
        
        if response.status_code == 207:
            print("✅ Fichiers dans le dossier Test-Documents:")
            # Parse simple du XML pour afficher les fichiers
            content = response.text
            if 'document-test.md' in content:
                print("   📄 document-test.md")
            if 'document-test.docx' in content:
                print("   📄 document-test.docx")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de l'upload: {e}")
        return False

def check_office_apps():
    """Vérifie les applications Office installées"""
    print("\n🏢 Vérification des applications Office")
    print("=" * 50)
    
    base_url = "https://nextcloud.local"
    username = "admin"
    password = "admin_secure_password"
    
    session = requests.Session()
    session.verify = False
    session.auth = (username, password)
    
    try:
        # Vérifier les apps installées
        apps_url = f"{base_url}/ocs/v2.php/apps/app-store/apps"
        response = session.get(apps_url, headers={
            'OCS-APIRequest': 'true'
        })
        
        if response.status_code == 200:
            print("✅ API des applications accessible")
            
        # Vérifier spécifiquement Collabora Online
        collabora_url = f"{base_url}/ocs/v2.php/apps/app-store/apps/richdocuments"
        response = session.get(collabora_url, headers={
            'OCS-APIRequest': 'true'
        })
        
        if response.status_code == 200:
            print("✅ App Collabora Online (richdocuments) détectée")
        else:
            print("❌ App Collabora Online non trouvée")
            
    except Exception as e:
        print(f"❌ Erreur vérification apps: {e}")

def main():
    """Fonction principale"""
    print("🧪 TEST COMPLET NEXTCLOUD OFFICE")
    print("=" * 60)
    
    # Tests principaux
    upload_ok = test_nextcloud_upload()
    check_office_apps()
    
    print("\n" + "=" * 60)
    print("📋 RÉSULTATS:")
    print(f"   Upload de fichiers: {'✅ OK' if upload_ok else '❌ Erreur'}")
    
    print("\n💡 INSTRUCTIONS pour tester manuellement:")
    print("1. Ouvrir https://nextcloud.local dans le navigateur")
    print("2. Se connecter avec: admin / admin_secure_password")
    print("3. Aller dans le dossier 'Test-Documents'")
    print("4. Cliquer sur 'document-test.docx'")
    print("5. Le document devrait s'ouvrir avec Collabora Online")
    
    print("\n🔧 Si problème d'ouverture:")
    print("1. Aller dans Paramètres > Administration > Collabora Online")
    print("2. Vérifier l'URL du serveur: https://nextcloud.local")
    print("3. Tester la connexion")
    print("4. Redémarrer si nécessaire: docker compose restart collabora nextcloud")

if __name__ == "__main__":
    main()