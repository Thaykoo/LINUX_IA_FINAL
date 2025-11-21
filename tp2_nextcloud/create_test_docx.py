#!/usr/bin/env python3
"""
Script pour créer un document Word simple sans dépendances externes
"""

import requests
from urllib3 import disable_warnings
from urllib3.exceptions import InsecureRequestWarning

# Désactiver les warnings SSL
disable_warnings(InsecureRequestWarning)

def create_simple_docx():
    """
    Crée un document Word minimal en utilisant le format OOXML de base
    """
    # Structure XML minimale d'un document Word
    content_types = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>'''

    rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>'''

    document = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:body>
<w:p>
<w:r>
<w:t>Document de test Nextcloud Office</w:t>
</w:r>
</w:p>
<w:p>
<w:r>
<w:t>Ce document a été créé pour tester l'intégration Collabora Online avec Nextcloud.</w:t>
</w:r>
</w:p>
<w:p>
<w:r>
<w:t>Infrastructure:</w:t>
</w:r>
</w:p>
<w:p>
<w:r>
<w:t>- Docker Compose</w:t>
</w:r>
</w:p>
<w:p>
<w:r>
<w:t>- NGINX reverse proxy</w:t>
</w:r>
</w:p>
<w:p>
<w:r>
<w:t>- PostgreSQL database</w:t>
</w:r>
</w:p>
<w:p>
<w:r>
<w:t>- Collabora Online</w:t>
</w:r>
</w:p>
</w:body>
</w:document>'''

    # Créer un ZIP (format DOCX) en mémoire
    import zipfile
    from io import BytesIO
    
    zip_buffer = BytesIO()
    
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        zip_file.writestr('[Content_Types].xml', content_types)
        zip_file.writestr('_rels/.rels', rels)
        zip_file.writestr('word/document.xml', document)
    
    zip_buffer.seek(0)
    return zip_buffer.getvalue()

def upload_test_document():
    """Upload le document de test vers Nextcloud"""
    print("📤 Création et upload d'un document Word de test")
    print("=" * 50)
    
    base_url = "https://nextcloud.local"
    username = "admin"
    password = "admin_secure_password"
    
    session = requests.Session()
    session.verify = False
    session.auth = (username, password)
    
    try:
        # Créer le document
        docx_content = create_simple_docx()
        print(f"✅ Document Word créé ({len(docx_content)} bytes)")
        
        # Upload vers Nextcloud
        upload_url = f"{base_url}/remote.php/dav/files/{username}/Test-Documents/document-collabora-test.docx"
        
        response = session.put(upload_url, data=docx_content, headers={
            'Content-Type': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        })
        
        if response.status_code in [201, 204]:
            print("✅ Document Word uploadé avec succès")
            return True
        else:
            print(f"❌ Erreur upload: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

def test_collabora_wopi():
    """Test l'endpoint WOPI pour vérifier Collabora"""
    print("\n🔗 Test des endpoints WOPI")
    print("=" * 50)
    
    base_url = "https://nextcloud.local"
    
    try:
        # Test discovery
        discovery_url = f"{base_url}/hosting/discovery"
        response = requests.get(discovery_url, verify=False, timeout=10)
        
        if response.status_code == 200:
            print("✅ Discovery endpoint accessible")
            
            # Chercher les actions Word dans la réponse XML
            if 'docx' in response.text and 'edit' in response.text:
                print("✅ Support d'édition .docx détecté")
            else:
                print("⚠️  Support .docx non confirmé dans discovery")
                
        else:
            print(f"❌ Discovery error: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Erreur WOPI: {e}")

def main():
    """Fonction principale"""
    print("🧪 CRÉATION DE DOCUMENT WORD DE TEST")
    print("=" * 60)
    
    success = upload_test_document()
    test_collabora_wopi()
    
    print("\n" + "=" * 60)
    if success:
        print("✅ DOCUMENT CRÉÉ ET UPLOADÉ AVEC SUCCÈS !")
        print("\n📋 INSTRUCTIONS POUR TESTER:")
        print("1. Ouvrir https://nextcloud.local")
        print("2. Se connecter: admin / admin_secure_password")
        print("3. Aller dans 'Test-Documents'")
        print("4. Cliquer sur 'document-collabora-test.docx'")
        print("5. Le document devrait s'ouvrir avec Collabora")
    else:
        print("❌ ERREUR LORS DE LA CRÉATION DU DOCUMENT")

if __name__ == "__main__":
    main()