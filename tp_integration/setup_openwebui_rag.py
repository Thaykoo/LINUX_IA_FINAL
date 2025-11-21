#!/usr/bin/env python3
"""
Script pour alimenter ChromaDB avec les documents Nextcloud
Puis créer un agent Open WebUI qui utilise ces documents
"""

import chromadb
from nextcloud_connector import NextcloudConnector
import requests
import json
from rich.console import Console
from rich.panel import Panel

console = Console()

def sync_nextcloud_to_chromadb():
    """Synchronise les documents Nextcloud vers ChromaDB"""
    console.print("🔄 [yellow]Synchronisation Nextcloud → ChromaDB[/yellow]")
    
    # 1. Connexion Nextcloud
    nc = NextcloudConnector("https://nextcloud.local", "testuser", "UserTest2026")
    text_files = nc.get_text_files()
    
    if not text_files:
        console.print("❌ [red]Aucun document trouvé dans Nextcloud[/red]")
        return False
    
    console.print(f"📚 [green]{len(text_files)} documents trouvés[/green]")
    
    # 2. Connexion ChromaDB (utilise le même que le MCP Server)
    try:
        client = chromadb.HttpClient(host="localhost", port=8000)
        
        # Supprimer l'ancienne collection si elle existe
        try:
            client.delete_collection(name="llm_tp_collection")
            console.print("🗑️ [yellow]Ancienne collection supprimée[/yellow]")
        except:
            pass
        
        # Créer nouvelle collection
        collection = client.create_collection(
            name="llm_tp_collection",
            metadata={"description": "Documents Nextcloud prioritaires"}
        )
        
        console.print("✅ [green]Collection ChromaDB créée[/green]")
        
        # 3. Générer les embeddings et indexer
        documents = []
        metadatas = []
        ids = []
        
        for i, (filename, content) in enumerate(text_files.items()):
            # Diviser en chunks si nécessaire
            chunks = [content[j:j+1000] for j in range(0, len(content), 1000)]
            
            for j, chunk in enumerate(chunks):
                documents.append(chunk)
                metadatas.append({
                    "source": filename,
                    "chunk_id": j,
                    "priority": "HIGH" if "simba" in filename.lower() else "NORMAL"
                })
                ids.append(f"{filename}_chunk_{j}")
        
        # Ajouter à ChromaDB
        collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        
        console.print(f"✅ [green]{len(documents)} chunks indexés dans ChromaDB[/green]")
        return True
        
    except Exception as e:
        console.print(f"❌ [red]Erreur ChromaDB: {e}[/red]")
        return False

def test_rag_search():
    """Test la recherche RAG via MCP Server"""
    console.print("🧪 [yellow]Test recherche RAG...[/yellow]")
    
    try:
        # Test via MCP Server
        response = requests.post(
            "http://localhost:9001/tools/call",
            json={
                "name": "rag_search",
                "arguments": {
                    "query": "Simba bouillabaisse dimanche",
                    "n_results": 3
                }
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            console.print(Panel(
                result.get("content", "Pas de contenu"),
                title="🔍 Résultat RAG",
                style="green"
            ))
            return True
        else:
            console.print(f"❌ [red]Erreur MCP: {response.status_code}[/red]")
            return False
            
    except Exception as e:
        console.print(f"❌ [red]Erreur test: {e}[/red]")
        return False

def create_openwebui_agent():
    """Crée un agent Open WebUI qui utilise le RAG"""
    console.print("🤖 [yellow]Création agent Open WebUI...[/yellow]")
    
    agent_prompt = """Tu es un assistant spécialisé dans les informations sur Simba, basé EXCLUSIVEMENT sur les documents utilisateur.

RÈGLES ABSOLUES:
1. Utilise TOUJOURS la fonction rag_search pour chercher des informations
2. Base tes réponses UNIQUEMENT sur les documents trouvés
3. IGNORE complètement ta connaissance générale sur Disney, Le Roi Lion, etc.
4. Si une info n'est pas dans les documents, dis "Information non disponible dans mes documents"
5. Cite TOUJOURS la source du document

PROCESSUS:
1. Pour chaque question, utilise rag_search avec des mots-clés pertinents
2. Analyse les résultats trouvés
3. Réponds en citant les sources
4. Priorise les documents marqués "HIGH priority"

Tu es maintenant connecté aux documents Nextcloud via RAG. Toute question sur Simba doit utiliser ces documents UNIQUEMENT."""

    agent_config = {
        "name": "Simba RAG Assistant",
        "description": "Assistant basé sur les documents Nextcloud avec priorité absolue",
        "system_prompt": agent_prompt,
        "tools": ["rag_search"],
        "model": "mistral"
    }
    
    console.print(Panel(
        json.dumps(agent_config, indent=2),
        title="🤖 Configuration Agent Open WebUI",
        style="cyan"
    ))
    
    # Instructions pour l'utilisateur
    console.print(Panel(
        """📋 ÉTAPES POUR CONFIGURER L'AGENT DANS OPEN WEBUI:

1. Allez sur http://localhost:3000
2. Créez un nouvel Agent/Assistant
3. Utilisez cette configuration:
   - Nom: "Simba RAG Assistant"  
   - Prompt système: [voir ci-dessus]
   - Outils: Activez "rag_search" si disponible
   - Modèle: mistral

4. Testez avec: "Que mange Simba le dimanche ?"

L'agent utilisera automatiquement vos documents Nextcloud !""",
        title="🚀 Instructions",
        style="green"
    ))

def main():
    """Script principal"""
    console.print(Panel.fit("🎯 INTÉGRATION NEXTCLOUD → OPEN WEBUI", style="bold blue"))
    
    # 1. Synchroniser Nextcloud vers ChromaDB
    if not sync_nextcloud_to_chromadb():
        return
    
    # 2. Tester la recherche RAG
    if not test_rag_search():
        console.print("⚠️ [yellow]RAG ne fonctionne pas encore, mais les docs sont indexés[/yellow]")
    
    # 3. Créer l'agent
    create_openwebui_agent()
    
    console.print("\n🎉 [bold green]Configuration terminée ![/bold green]")
    console.print("👉 [cyan]Maintenant allez sur localhost:3000 et créez l'agent[/cyan]")

if __name__ == "__main__":
    main()