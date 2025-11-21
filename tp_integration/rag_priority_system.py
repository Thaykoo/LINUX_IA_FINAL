#!/usr/bin/env python3
"""
Système RAG Prioritaire - Nextcloud + LLM
Les documents utilisateur ont TOUJOURS la priorité sur les connaissances générales
"""

import os
import requests
import json
from pathlib import Path
import chromadb
from chromadb.config import Settings
import time
from typing import List, Dict, Any
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich import print as rprint

console = Console()

class NextcloudPriorityRAG:
    """RAG avec priorité absolue aux documents Nextcloud"""
    
    def __init__(self):
        # Configuration Nextcloud
        self.nextcloud_url = "https://nextcloud.local"
        self.username = "testuser"
        self.password = "UserTest2026"
        
        # Configuration LLM (LiteLLM local)
        self.litellm_url = "http://localhost:4000"
        self.model = "gpt-3.5-turbo"  # Via LiteLLM vers Ollama
        
        # ChromaDB pour le stockage vectoriel
        self.chroma_client = chromadb.PersistentClient(path="./chroma_nextcloud_db")
        self.collection_name = "nextcloud_docs"
        
        # Session requests
        self.session = requests.Session()
        self.session.verify = False  # Pour les certificats auto-signés
        self.session.auth = (self.username, self.password)
        
        console.print("🚀 [bold blue]Système RAG Prioritaire initialisé[/bold blue]")
        
    def get_nextcloud_documents(self) -> List[Dict]:
        """Récupère tous les documents du compte testuser"""
        console.print("📚 [yellow]Récupération des documents Nextcloud...[/yellow]")
        
        documents = []
        
        try:
            # Importer le connecteur qui fonctionne
            from nextcloud_connector import NextcloudConnector
            
            # Utiliser le connecteur testé
            nc = NextcloudConnector(self.nextcloud_url, self.username, self.password)
            
            # Récupérer tous les fichiers texte
            text_files = nc.get_text_files()
            
            # Convertir au format attendu
            for filename, content in text_files.items():
                file_ext = filename.split('.')[-1].lower() if '.' in filename else 'txt'
                documents.append({
                    'name': filename,
                    'path': f"/{filename}",
                    'content': content,
                    'type': file_ext,
                    'url': f"{self.nextcloud_url}/remote.php/dav/files/{self.username}/{filename}"
                })
                console.print(f"   ✅ {filename}")
                
            console.print(f"📄 [green]{len(documents)} documents trouvés[/green]")
            return documents
            
        except Exception as e:
            console.print(f"❌ [red]Erreur: {e}[/red]")
            return []
    
    def create_or_update_collection(self, documents: List[Dict]):
        """Crée/met à jour la collection vectorielle avec priorité"""
        console.print("🔄 [yellow]Mise à jour de la base vectorielle...[/yellow]")
        
        try:
            # Supprimer l'ancienne collection si elle existe
            try:
                self.chroma_client.delete_collection(self.collection_name)
            except:
                pass
            
            # Créer une nouvelle collection
            collection = self.chroma_client.create_collection(
                name=self.collection_name,
                metadata={"description": "Documents Nextcloud avec priorité"}
            )
            
            # Préparer les données pour l'indexation
            texts = []
            metadatas = []
            ids = []
            
            for i, doc in enumerate(documents):
                # Diviser le contenu en chunks si nécessaire
                content = doc['content']
                chunks = self.split_text(content, max_length=500)
                
                for j, chunk in enumerate(chunks):
                    texts.append(chunk)
                    metadatas.append({
                        'source': doc['name'],
                        'path': doc['path'],
                        'type': doc['type'],
                        'chunk_id': j,
                        'priority': 'HIGH'  # Marque de priorité
                    })
                    ids.append(f"{doc['name']}_chunk_{j}")
            
            # Ajouter à la collection
            if texts:
                collection.add(
                    documents=texts,
                    metadatas=metadatas,
                    ids=ids
                )
                
                console.print(f"✅ [green]{len(texts)} chunks indexés avec priorité[/green]")
            
            return collection
            
        except Exception as e:
            console.print(f"❌ [red]Erreur indexation: {e}[/red]")
            return None
    
    def split_text(self, text: str, max_length: int = 500) -> List[str]:
        """Divise le texte en chunks"""
        chunks = []
        words = text.split()
        current_chunk = []
        current_length = 0
        
        for word in words:
            if current_length + len(word) > max_length and current_chunk:
                chunks.append(' '.join(current_chunk))
                current_chunk = [word]
                current_length = len(word)
            else:
                current_chunk.append(word)
                current_length += len(word) + 1
        
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks
    
    def search_documents(self, query: str, n_results: int = 5) -> List[Dict]:
        """Recherche dans les documents avec priorité"""
        try:
            collection = self.chroma_client.get_collection(self.collection_name)
            
            results = collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            # Formater les résultats
            formatted_results = []
            if results and results['documents'] and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    metadata = results['metadatas'][0][i] if results['metadatas'] else {}
                    formatted_results.append({
                        'content': doc,
                        'source': metadata.get('source', 'Unknown'),
                        'relevance': results['distances'][0][i] if results['distances'] else 0,
                        'priority': metadata.get('priority', 'NORMAL')
                    })
            
            return formatted_results
            
        except Exception as e:
            console.print(f"❌ [red]Erreur recherche: {e}[/red]")
            return []
    
    def query_llm(self, question: str, context_docs: List[Dict]) -> str:
        """Interroge le LLM avec contexte prioritaire"""
        
        # Construire le contexte à partir des documents
        context = ""
        sources = []
        
        for doc in context_docs:
            context += f"Document: {doc['source']}\n"
            context += f"Contenu: {doc['content']}\n"
            context += "---\n"
            sources.append(doc['source'])
        
        # Prompt avec priorité absolue aux documents
        system_prompt = """Tu es un assistant qui répond UNIQUEMENT basé sur les documents fournis.

RÈGLES ABSOLUES:
1. Tu dois TOUJOURS prioriser les informations des documents fournis
2. Si l'information est dans les documents, utilise UNIQUEMENT ces informations
3. Ne jamais contredire ou compléter avec tes connaissances générales
4. Si l'info n'est pas dans les documents, dis clairement "Cette information n'est pas dans vos documents"
5. Cite toujours la source (nom du document) de tes réponses

Les documents fournis sont la vérité absolue pour cette conversation."""

        user_prompt = f"""Question: {question}

Documents disponibles:
{context}

Réponds en te basant EXCLUSIVEMENT sur ces documents. Cite tes sources."""

        try:
            # Requête vers LiteLLM
            response = requests.post(
                f"{self.litellm_url}/chat/completions",
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    "temperature": 0.3,  # Peu de créativité pour rester factuel
                    "max_tokens": 500
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                answer = result['choices'][0]['message']['content']
                
                # Ajouter les sources
                if sources:
                    answer += f"\n\n📚 Sources: {', '.join(set(sources))}"
                
                return answer
            else:
                return f"❌ Erreur LLM (code {response.status_code})"
                
        except Exception as e:
            return f"❌ Erreur connexion LLM: {e}"
    
    def sync_and_ready(self):
        """Synchronise tout et prépare le système"""
        console.print("🔄 [bold yellow]Synchronisation complète...[/bold yellow]")
        
        # 1. Récupérer les documents
        documents = self.get_nextcloud_documents()
        
        if not documents:
            console.print("⚠️ [yellow]Aucun document trouvé[/yellow]")
            return False
        
        # 2. Indexer dans ChromaDB
        collection = self.create_or_update_collection(documents)
        
        if collection:
            console.print("✅ [bold green]Système RAG prêt avec priorité documents![/bold green]")
            return True
        else:
            console.print("❌ [bold red]Échec de la synchronisation[/bold red]")
            return False
    
    def chat_mode(self):
        """Mode chat interactif avec priorité documents"""
        console.print("\n💬 [bold blue]Mode Chat Prioritaire[/bold blue]")
        console.print("[dim]Vos documents Nextcloud ont TOUJOURS la priorité![/dim]")
        console.print("[dim]Tapez 'quit' pour quitter, 'sync' pour resynchroniser[/dim]")
        
        while True:
            try:
                question = Prompt.ask("\n[bold cyan]❓ Votre question")
                
                if question.lower() in ['quit', 'exit', 'q']:
                    console.print("👋 [bold yellow]Au revoir![/bold yellow]")
                    break
                elif question.lower() == 'sync':
                    self.sync_and_ready()
                    continue
                
                # Recherche dans les documents
                console.print("🔍 [yellow]Recherche dans vos documents...[/yellow]")
                relevant_docs = self.search_documents(question)
                
                if relevant_docs:
                    # Interroger le LLM avec les documents
                    console.print("🤖 [yellow]Génération de la réponse...[/yellow]")
                    answer = self.query_llm(question, relevant_docs)
                    
                    # Afficher la réponse
                    panel = Panel(
                        answer,
                        title="🎯 Réponse basée sur VOS documents",
                        title_align="left",
                        border_style="green"
                    )
                    console.print(panel)
                else:
                    console.print("📭 [yellow]Aucun document pertinent trouvé pour cette question[/yellow]")
                
            except KeyboardInterrupt:
                console.print("\n👋 [bold yellow]Au revoir![/bold yellow]")
                break
            except Exception as e:
                console.print(f"❌ [bold red]Erreur: {e}[/bold red]")

def main():
    """Point d'entrée principal"""
    console.print("🎯 [bold blue]RAG PRIORITAIRE - Documents Nextcloud[/bold blue]")
    
    # Initialiser le système
    rag = NextcloudPriorityRAG()
    
    # Synchroniser
    if rag.sync_and_ready():
        # Lancer le chat
        rag.chat_mode()
    else:
        console.print("❌ [bold red]Impossible de démarrer le système RAG[/bold red]")

if __name__ == "__main__":
    main()