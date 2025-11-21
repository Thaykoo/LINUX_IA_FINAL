#!/usr/bin/env python3
"""
Import direct des documents Nextcloud vers ChromaDB
"""

import chromadb
from nextcloud_connector import NextcloudConnector
import requests
import json
from rich.console import Console
from rich.panel import Panel

console = Console()

def import_nextcloud_to_chromadb():
    """Import direct des documents Nextcloud vers ChromaDB"""
    console.print("🔄 [yellow]Import Nextcloud → ChromaDB[/yellow]")
    
    try:
        # 1. Connexion Nextcloud
        nc = NextcloudConnector("https://nextcloud.local", "testuser", "UserTest2026")
        text_files = nc.get_text_files()
        
        console.print(f"📚 [green]{len(text_files)} fichiers récupérés de Nextcloud[/green]")
        
        # 2. Connexion ChromaDB
        client = chromadb.HttpClient(host="localhost", port=8000)
        
        # Supprimer ancienne collection
        try:
            client.delete_collection(name="llm_tp_collection")
            console.print("🗑️ [yellow]Ancienne collection supprimée[/yellow]")
        except:
            pass
        
        # Créer nouvelle collection
        collection = client.create_collection(name="llm_tp_collection")
        console.print("✅ [green]Collection créée[/green]")
        
        # 3. Préparer les documents pour ChromaDB
        documents = []
        metadatas = []
        ids = []
        
        for filename, content in text_files.items():
            # Diviser en chunks de 500 caractères
            chunk_size = 500
            chunks = [content[i:i+chunk_size] for i in range(0, len(content), chunk_size)]
            
            for i, chunk in enumerate(chunks):
                if len(chunk.strip()) > 10:  # Ignorer les chunks vides
                    documents.append(chunk)
                    metadatas.append({
                        "source": filename,
                        "chunk_id": i,
                        "priority": "HIGH" if "simba" in filename.lower() else "NORMAL"
                    })
                    ids.append(f"{filename.replace('.', '_')}_{i}")
        
        # 4. Ajouter à ChromaDB en lots
        batch_size = 50
        for i in range(0, len(documents), batch_size):
            batch_docs = documents[i:i+batch_size]
            batch_metas = metadatas[i:i+batch_size]
            batch_ids = ids[i:i+batch_size]
            
            collection.add(
                documents=batch_docs,
                metadatas=batch_metas,
                ids=batch_ids
            )
            console.print(f"📦 Lot {i//batch_size + 1}: {len(batch_docs)} chunks ajoutés")
        
        console.print(f"✅ [green]Total: {len(documents)} chunks indexés![/green]")
        
        return True
        
    except Exception as e:
        console.print(f"❌ [red]Erreur: {e}[/red]")
        return False

def test_rag_after_import():
    """Test RAG après import"""
    console.print("\n🧪 [yellow]Test recherche RAG...[/yellow]")
    
    try:
        response = requests.post(
            "http://localhost:9001/tools/call",
            json={
                "name": "rag_search",
                "arguments": {
                    "query": "Simba bouillabaisse âge",
                    "n_results": 5
                }
            },
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            content = result.get("content", "")
            
            console.print(Panel(
                content,
                title="🔍 Résultats RAG",
                style="green"
            ))
            
            # Vérifier si on trouve des infos sur Simba
            if "simba" in content.lower() or "32 ans" in content or "bouillabaisse" in content:
                console.print("✅ [green]RAG trouve bien vos documents Simba![/green]")
                return True
            else:
                console.print("⚠️ [yellow]RAG ne trouve pas d'infos Simba spécifiques[/yellow]")
                return False
        else:
            console.print(f"❌ [red]Erreur MCP: {response.status_code}[/red]")
            return False
            
    except Exception as e:
        console.print(f"❌ [red]Erreur test: {e}[/red]")
        return False

def create_openwebui_function():
    """Créer une fonction pour Open WebUI"""
    console.print("\n🤖 [yellow]Configuration pour Open WebUI...[/yellow]")
    
    function_code = '''
def get_simba_info(query: str) -> str:
    """Récupère les informations sur Simba depuis les documents Nextcloud via RAG"""
    import requests
    
    try:
        response = requests.post(
            "http://localhost:9001/tools/call",
            json={
                "name": "rag_search",
                "arguments": {
                    "query": query,
                    "n_results": 3
                }
            },
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            content = result.get("content", "")
            
            if "simba" in content.lower():
                return f"📚 Informations trouvées dans vos documents:\\n{content}"
            else:
                return "ℹ️ Aucune information spécifique trouvée dans vos documents"
        else:
            return f"❌ Erreur de recherche: {response.status_code}"
            
    except Exception as e:
        return f"❌ Erreur: {str(e)}"
'''
    
    console.print(Panel(
        function_code,
        title="📋 Fonction Open WebUI à créer",
        style="cyan"
    ))
    
    console.print(Panel(
        """🚀 ÉTAPES POUR OPEN WEBUI:

1. Allez sur http://localhost:3000
2. Allez dans "Functions" (Fonctions)  
3. Créez une nouvelle fonction avec le code ci-dessus
4. Nommez-la "get_simba_info"
5. Activez la fonction
6. Créez un Agent qui utilise cette fonction
7. Testez avec: "Utilise get_simba_info pour me dire l'âge de Simba"

✅ L'Agent aura alors accès DIRECT à vos documents Nextcloud !""",
        title="📋 Configuration Open WebUI",
        style="green"
    ))

def main():
    """Script principal d'import"""
    console.print(Panel.fit("🎯 IMPORT AUTOMATIQUE NEXTCLOUD → OPEN WEBUI", style="bold blue"))
    
    # 1. Import des documents
    if not import_nextcloud_to_chromadb():
        console.print("❌ [red]Échec de l'import[/red]")
        return
    
    # 2. Test RAG
    if test_rag_after_import():
        console.print("\n🎉 [bold green]Succès ! Vos documents sont maintenant accessibles via RAG[/bold green]")
    else:
        console.print("\n⚠️ [yellow]Import réussi mais test RAG à vérifier[/yellow]")
    
    # 3. Instructions Open WebUI
    create_openwebui_function()

if __name__ == "__main__":
    main()