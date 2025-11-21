#!/usr/bin/env python3
"""
SYSTÈME RAG COMPLET : Nextcloud → ChromaDB → Modèles IA
Synchronise automatiquement les documents de testuser avec les modèles Mistral/Llama
"""

import requests
import json
import chromadb
from nextcloud_connector import NextcloudConnector
import time
from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
import urllib3

urllib3.disable_warnings()
console = Console()

class NextcloudRAGSystem:
    def __init__(self):
        # Configuration
        self.nextcloud_url = "https://nextcloud.local"
        self.username = "testuser"
        self.password = "UserTest2026"
        
        # ChromaDB (TP1)
        self.chromadb_url = "http://localhost:8000"
        self.collection_name = "nextcloud_documents"
        
        # LiteLLM (TP1)
        self.litellm_url = "http://localhost:4000"
        
        console.print("🚀 [bold blue]Système RAG Nextcloud → TP1 initialisé[/bold blue]")
    
    def sync_documents_to_chromadb(self):
        """Synchronise les documents Nextcloud vers ChromaDB TP1"""
        console.print("📚 [yellow]Synchronisation Nextcloud → ChromaDB...[/yellow]")
        
        try:
            # 1. Récupérer les documents Nextcloud
            nc = NextcloudConnector(self.nextcloud_url, self.username, self.password)
            documents = nc.get_text_files()
            
            if not documents:
                console.print("❌ [red]Aucun document trouvé dans Nextcloud[/red]")
                return False
            
            console.print(f"📄 [green]{len(documents)} documents trouvés dans Nextcloud[/green]")
            
            # 2. Connexion ChromaDB
            client = chromadb.HttpClient(host="localhost", port=8000)
            
            # Supprimer l'ancienne collection
            try:
                client.delete_collection(name=self.collection_name)
                console.print("🗑️ [yellow]Ancienne collection supprimée[/yellow]")
            except:
                pass
            
            # Créer nouvelle collection
            collection = client.create_collection(
                name=self.collection_name,
                metadata={"description": f"Documents Nextcloud de {self.username}"}
            )
            
            # 3. Indexer les documents
            docs_to_add = []
            metadatas = []
            ids = []
            
            for filename, content in documents.items():
                # Diviser en chunks si nécessaire
                max_chunk_size = 1000
                chunks = [content[i:i+max_chunk_size] for i in range(0, len(content), max_chunk_size)]
                
                for i, chunk in enumerate(chunks):
                    docs_to_add.append(chunk)
                    metadatas.append({
                        "filename": filename,
                        "username": self.username,
                        "chunk_index": i,
                        "total_chunks": len(chunks),
                        "sync_time": datetime.now().isoformat(),
                        "priority": "HIGH" if any(word in filename.lower() for word in ['simba', 'important', 'urgent']) else "NORMAL"
                    })
                    ids.append(f"{filename}_chunk_{i}")
            
            # Ajouter à ChromaDB
            if docs_to_add:
                collection.add(
                    documents=docs_to_add,
                    metadatas=metadatas,
                    ids=ids
                )
                
                console.print(f"✅ [green]{len(docs_to_add)} chunks indexés dans ChromaDB[/green]")
                return True
            
        except Exception as e:
            console.print(f"❌ [red]Erreur synchronisation: {e}[/red]")
            return False
    
    def search_documents(self, query, n_results=3):
        """Recherche dans les documents via ChromaDB"""
        try:
            client = chromadb.HttpClient(host="localhost", port=8000)
            collection = client.get_collection(name=self.collection_name)
            
            # Recherche sémantique
            results = collection.query(
                query_texts=[query],
                n_results=n_results,
                where={"username": self.username}  # Filtrer par utilisateur
            )
            
            return results
        except Exception as e:
            console.print(f"❌ [red]Erreur recherche: {e}[/red]")
            return None
    
    def query_with_documents(self, question, model="ollama/mistral"):
        """Interroge le LLM avec le contexte des documents utilisateur"""
        console.print(f"🤖 [yellow]Question: {question}[/yellow]")
        
        # 1. Rechercher dans les documents
        search_results = self.search_documents(question)
        
        if not search_results or not search_results['documents'][0]:
            return "❌ Aucun document trouvé pour répondre à cette question."
        
        # 2. Construire le contexte
        context_docs = []
        for i, (doc, metadata) in enumerate(zip(search_results['documents'][0], search_results['metadatas'][0])):
            context_docs.append(f"Document '{metadata['filename']}':\n{doc}")
        
        context = "\n\n".join(context_docs)
        
        # 3. Prompt avec priorité aux documents utilisateur
        prompt = f"""INSTRUCTIONS ABSOLUES:
- Tu dois UNIQUEMENT utiliser les informations des documents fournis ci-dessous
- Ces documents appartiennent à l'utilisateur {self.username}
- IGNORE complètement ta connaissance générale sur ce sujet
- Si l'information n'est pas dans les documents fournis, dis "Cette information n'est pas disponible dans vos documents"
- CITE TOUJOURS la source (nom du fichier)

DOCUMENTS DE L'UTILISATEUR {self.username}:
{context}

QUESTION: {question}

RÉPONSE (basée EXCLUSIVEMENT sur les documents ci-dessus):"""

        # 4. Interroger le LLM via LiteLLM
        try:
            response = requests.post(
                f"{self.litellm_url}/chat/completions",
                headers={"Content-Type": "application/json"},
                json={
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.1,  # Réponses factuelles
                    "max_tokens": 500
                },
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                answer = data['choices'][0]['message']['content']
                return answer
            else:
                return f"❌ Erreur LLM: {response.status_code}"
                
        except Exception as e:
            return f"❌ Erreur: {e}"
    
    def create_test_interface(self):
        """Interface de test pour le système RAG"""
        console.print(Panel.fit("🎯 SYSTÈME RAG NEXTCLOUD + TP1", style="bold green"))
        
        # Test de synchronisation
        if not self.sync_documents_to_chromadb():
            console.print("❌ [red]Échec de la synchronisation[/red]")
            return
        
        console.print("✅ [green]Synchronisation réussie ![/green]")
        
        # Questions de test automatiques
        test_questions = [
            "Que mange Simba le dimanche ?",
            "Quel âge a Simba ?", 
            "Où vit Simba ?",
            "Qui est le vétérinaire de Simba ?",
            "Quels sont les modèles d'IA disponibles ?"
        ]
        
        console.print("\n🧪 [bold cyan]Tests automatiques avec vos documents:[/bold cyan]")
        
        for question in test_questions:
            console.print(f"\n❓ [cyan]{question}[/cyan]")
            answer = self.query_with_documents(question)
            
            console.print(Panel(
                answer,
                title="🤖 Réponse basée sur VOS documents Nextcloud",
                style="green" if "n'est pas disponible" not in answer else "yellow"
            ))
        
        # Interface interactive
        console.print(f"\n{'='*60}")
        console.print("🎮 [bold yellow]Mode interactif - Testez avec vos propres questions ![/bold yellow]")
        
        while True:
            try:
                question = input("\n❓ Votre question (ou 'quit' pour quitter): ")
                
                if question.lower() in ['quit', 'exit', 'q']:
                    break
                
                answer = self.query_with_documents(question)
                
                console.print(Panel(
                    answer,
                    title="🤖 Réponse personnalisée",
                    style="green"
                ))
                
            except KeyboardInterrupt:
                break
        
        console.print("\n🎉 [bold green]Test terminé ! Votre système RAG Nextcloud → TP1 fonctionne ![/bold green]")

def main():
    """Lancement du système RAG complet"""
    rag_system = NextcloudRAGSystem()
    rag_system.create_test_interface()

if __name__ == "__main__":
    main()