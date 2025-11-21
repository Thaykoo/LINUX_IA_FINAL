#!/usr/bin/env python3
"""
Synchronisation Nextcloud → RAG + Test
Solution simple pour TP1+TP2
"""

import requests
import chromadb
from pathlib import Path
import sys

# Désactiver les warnings SSL
requests.packages.urllib3.disable_warnings()

def get_nextcloud_documents():
    """Récupérer les documents depuis Nextcloud via WebDAV"""
    
    print("📡 Connexion à Nextcloud...")
    
    # Credentials
    user = "testuser"
    password = "UserTest2026"
    base_url = "https://nextcloud.local/remote.php/dav/files/testuser/Test-Documents/"
    
    try:
        # Lister les fichiers
        response = requests.request(
            "PROPFIND",
            base_url,
            auth=(user, password),
            verify=False,
            headers={"Depth": "1"}
        )
        
        if response.status_code != 207:
            print(f"❌ Erreur connexion Nextcloud: {response.status_code}")
            return []
        
        # Parser la réponse pour extraire les noms de fichiers
        import xml.etree.ElementTree as ET
        root = ET.fromstring(response.text)
        
        files = []
        for response_elem in root.findall(".//{DAV:}response"):
            href = response_elem.find("{DAV:}href")
            if href is not None:
                filename = href.text.split("/")[-1]
                if filename and filename not in ["", "Test-Documents"]:
                    files.append(filename)
        
        print(f"✅ {len(files)} fichiers trouvés dans Nextcloud")
        return files
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return []

def download_file(filename):
    """Télécharger un fichier depuis Nextcloud"""
    
    user = "testuser"
    password = "UserTest2026"
    url = f"https://nextcloud.local/remote.php/dav/files/testuser/Test-Documents/{filename}"
    
    try:
        response = requests.get(url, auth=(user, password), verify=False)
        if response.status_code == 200:
            return response.text
        else:
            print(f"⚠️  Impossible de lire {filename}")
            return None
    except Exception as e:
        print(f"❌ Erreur download {filename}: {e}")
        return None

def sync_to_chroma():
    """Synchroniser les documents Nextcloud vers ChromaDB"""
    
    print("\n🔄 SYNCHRONISATION NEXTCLOUD → RAG")
    print("=" * 50)
    
    # 1. Récupérer les fichiers depuis Nextcloud
    files = get_nextcloud_documents()
    
    if not files:
        print("❌ Aucun fichier à synchroniser")
        return False
    
    # 2. Connexion ChromaDB
    print("\n📦 Connexion ChromaDB...")
    try:
        client = chromadb.PersistentClient(path="./chroma_nextcloud_db")
        print("✅ ChromaDB connecté")
    except Exception as e:
        print(f"❌ Erreur ChromaDB: {e}")
        return False
    
    # 3. Créer/récupérer la collection
    try:
        # Supprimer l'ancienne collection
        try:
            client.delete_collection(name="nextcloud_docs")
        except:
            pass
        
        collection = client.create_collection(name="nextcloud_docs")
        print("✅ Collection créée")
    except Exception as e:
        print(f"❌ Erreur collection: {e}")
        return False
    
    # 4. Importer les documents
    print("\n📚 Import des documents...")
    documents_imported = 0
    
    for filename in files:
        # Télécharger le contenu
        content = download_file(filename)
        
        if content and len(content.strip()) > 10:
            # Diviser en chunks
            chunk_size = 500
            chunks = [content[i:i+chunk_size] for i in range(0, len(content), chunk_size)]
            
            for i, chunk in enumerate(chunks):
                if len(chunk.strip()) > 10:
                    try:
                        collection.add(
                            documents=[chunk],
                            metadatas=[{
                                "filename": filename,
                                "chunk": i,
                                "source": "nextcloud"
                            }],
                            ids=[f"{filename}_chunk_{i}"]
                        )
                        documents_imported += 1
                    except Exception as e:
                        print(f"⚠️  Erreur import chunk {i} de {filename}: {e}")
            
            print(f"  ✅ {filename}: {len(chunks)} chunks importés")
    
    print(f"\n✅ {documents_imported} chunks importés dans ChromaDB")
    return True

def test_rag():
    """Tester que le RAG peut interroger les documents"""
    
    print("\n🧪 TEST DU RAG")
    print("=" * 50)
    
    try:
        client = chromadb.PersistentClient(path="./chroma_nextcloud_db")
        collection = client.get_collection(name="nextcloud_docs")
        
        # Compter les documents
        count = collection.count()
        print(f"📊 Documents dans ChromaDB: {count}")
        
        if count == 0:
            print("❌ Aucun document dans le RAG")
            return False
        
        # Faire une requête de test
        print("\n🔍 Requête de test: 'test'")
        results = collection.query(
            query_texts=["test"],
            n_results=min(3, count)
        )
        
        if results and results['documents']:
            print(f"✅ {len(results['documents'][0])} résultats trouvés:")
            for i, doc in enumerate(results['documents'][0], 1):
                print(f"\n  📄 Résultat {i}:")
                print(f"     {doc[:100]}...")
                if results['metadatas'] and results['metadatas'][0]:
                    meta = results['metadatas'][0][i-1]
                    print(f"     Source: {meta.get('filename', 'unknown')}")
            return True
        else:
            print("⚠️  Aucun résultat trouvé")
            return False
            
    except Exception as e:
        print(f"❌ Erreur test RAG: {e}")
        return False

def main():
    """Fonction principale"""
    
    print("\n" + "="*50)
    print("  SYNCHRONISATION NEXTCLOUD → RAG")
    print("  TP1 + TP2 Integration")
    print("="*50)
    
    # 1. Synchroniser
    if not sync_to_chroma():
        print("\n❌ Échec de la synchronisation")
        sys.exit(1)
    
    # 2. Tester
    if not test_rag():
        print("\n⚠️  Synchronisation OK mais test RAG échoué")
        sys.exit(1)
    
    print("\n" + "="*50)
    print("✅ SYNCHRONISATION ET TEST RÉUSSIS !")
    print("="*50)
    print("\n📋 Prochaines étapes:")
    print("  1. Les documents Nextcloud sont maintenant dans le RAG")
    print("  2. Vous pouvez les interroger avec votre LLM")
    print("  3. Les fichiers .txt de Nextcloud sont utilisables")
    print("\n🚀 Le RAG peut maintenant lire vos documents Nextcloud !")

if __name__ == "__main__":
    main()
