#!/usr/bin/env python3
"""
Synchronisation rapide Nextcloud → ChromaDB
"""

import chromadb
from nextcloud_connector import NextcloudConnector
from rich.console import Console
import urllib3

urllib3.disable_warnings()
console = Console()

def sync_documents():
    console.print("🔄 [yellow]Synchronisation Nextcloud → ChromaDB...[/yellow]")
    
    try:
        # 1. Récupérer documents Nextcloud
        nc = NextcloudConnector("https://nextcloud.local", "testuser", "UserTest2026")
        documents = nc.get_text_files()
        
        console.print(f"📚 [green]{len(documents)} documents trouvés[/green]")
        
        # 2. ChromaDB
        client = chromadb.HttpClient(host="localhost", port=8000)
        
        # Supprimer ancienne collection
        try:
            client.delete_collection("user_documents")
        except:
            pass
        
        # Nouvelle collection
        collection = client.create_collection(
            name="user_documents",
            metadata={"user": "testuser"}
        )
        
        # 3. Indexer documents
        docs = []
        metadatas = []
        ids = []
        
        for filename, content in documents.items():
            docs.append(content)
            metadatas.append({
                "filename": filename,
                "user": "testuser"
            })
            ids.append(f"doc_{filename}")
        
        collection.add(
            documents=docs,
            metadatas=metadatas,
            ids=ids
        )
        
        console.print(f"✅ [green]{len(docs)} documents indexés dans ChromaDB[/green]")
        
        # 4. Test de recherche
        results = collection.query(
            query_texts=["lion Simba"],
            n_results=2
        )
        
        console.print("🔍 [cyan]Test recherche 'lion Simba':[/cyan]")
        for doc, meta in zip(results['documents'][0], results['metadatas'][0]):
            console.print(f"📄 {meta['filename']}: {doc[:100]}...")
        
        return True
        
    except Exception as e:
        console.print(f"❌ [red]Erreur: {e}[/red]")
        return False

if __name__ == "__main__":
    sync_documents()