#!/usr/bin/env python3
"""
Test du système RAG Prioritaire - Version de test
Teste la récupération et indexation des documents Nextcloud
"""

import os
import requests
import json
from pathlib import Path
import chromadb
from rich.console import Console
from rich.panel import Panel
from rich import print as rprint
import urllib3

# Désactiver les warnings SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

console = Console()

class NextcloudRAGTest:
    """Version de test du RAG prioritaire"""
    
    def __init__(self):
        self.nextcloud_url = "https://nextcloud.local"
        self.username = "testuser"
        self.password = "UserTest2026"
        
        # Session requests
        self.session = requests.Session()
        self.session.verify = False
        self.session.auth = (self.username, self.password)
        
        console.print("🧪 [bold blue]Test du système RAG prioritaire[/bold blue]")
    
    def test_nextcloud_connection(self):
        """Test la connexion Nextcloud"""
        console.print("\n🔍 [yellow]Test connexion Nextcloud...[/yellow]")
        
        try:
            url = f"{self.nextcloud_url}/remote.php/dav/files/{self.username}/"
            response = self.session.get(url)
            
            if response.status_code == 200:
                console.print("✅ [green]Connexion Nextcloud OK[/green]")
                return True
            else:
                console.print(f"❌ [red]Erreur connexion: {response.status_code}[/red]")
                return False
        except Exception as e:
            console.print(f"❌ [red]Erreur: {e}[/red]")
            return False
    
    def list_documents(self):
        """Liste les documents disponibles"""
        console.print("\n📚 [yellow]Documents disponibles...[/yellow]")
        
        try:
            # Lister les fichiers dans le répertoire principal
            url = f"{self.nextcloud_url}/remote.php/dav/files/{self.username}/"
            headers = {'Depth': '1'}
            
            response = self.session.request('PROPFIND', url, headers=headers)
            
            if response.status_code == 207:
                content = response.text
                
                # Extraire les noms de fichiers (méthode simple)
                import re
                files = re.findall(r'/files/[^/]+/([^<]+\.(md|txt|py))', content)
                
                documents = []
                for filename, ext in files:
                    if filename and not filename.startswith('.'):
                        documents.append(filename)
                        console.print(f"   📄 {filename}")
                
                return documents
            else:
                console.print(f"❌ [red]Erreur listage: {response.status_code}[/red]")
                return []
                
        except Exception as e:
            console.print(f"❌ [red]Erreur: {e}[/red]")
            return []
    
    def read_document(self, filename):
        """Lit le contenu d'un document"""
        try:
            url = f"{self.nextcloud_url}/remote.php/dav/files/{self.username}/{filename}"
            response = self.session.get(url)
            
            if response.status_code == 200:
                return response.text
            else:
                return None
        except:
            return None
    
    def test_simba_document(self):
        """Test spécifique du document Simba"""
        console.print("\n🦁 [yellow]Test du document Simba...[/yellow]")
        
        content = self.read_document("simba_infos.md")
        if content:
            console.print("✅ [green]Document Simba trouvé![/green]")
            
            # Chercher l'info sur la bouillabaisse
            if "bouillabaisse" in content.lower():
                console.print("🍲 [green]Info bouillabaisse détectée![/green]")
                
                # Extraire les lignes pertinentes
                lines = content.split('\n')
                relevant_lines = [line for line in lines if 'bouillabaisse' in line.lower() or 'dimanche' in line.lower()]
                
                if relevant_lines:
                    panel = Panel(
                        '\n'.join(relevant_lines[:5]),
                        title="📋 Informations trouvées sur Simba",
                        border_style="green"
                    )
                    console.print(panel)
                
                return True
            else:
                console.print("⚠️ [yellow]Info bouillabaisse non trouvée[/yellow]")
        else:
            console.print("❌ [red]Document Simba non trouvé[/red]")
        
        return False
    
    def test_chromadb(self):
        """Test ChromaDB local"""
        console.print("\n🗄️ [yellow]Test ChromaDB...[/yellow]")
        
        try:
            # Créer un client ChromaDB local
            client = chromadb.PersistentClient(path="./test_chroma_db")
            
            # Créer une collection de test
            try:
                client.delete_collection("test_collection")
            except:
                pass
            
            collection = client.create_collection("test_collection")
            
            # Ajouter un document de test
            collection.add(
                documents=["Simba mange de la bouillabaisse le dimanche"],
                metadatas=[{"source": "simba_infos.md", "priority": "HIGH"}],
                ids=["test_doc_1"]
            )
            
            # Tester la recherche
            results = collection.query(
                query_texts=["Que mange Simba le dimanche?"],
                n_results=1
            )
            
            if results['documents'][0]:
                console.print("✅ [green]ChromaDB fonctionne![/green]")
                console.print(f"   📄 Résultat: {results['documents'][0][0]}")
                return True
            
        except Exception as e:
            console.print(f"❌ [red]Erreur ChromaDB: {e}[/red]")
        
        return False
    
    def simulation_llm_response(self, query: str, context: str):
        """Simule une réponse LLM prioritaire"""
        console.print(f"\n🤖 [yellow]Simulation LLM pour: '{query}'[/yellow]")
        
        # Simulation de logique prioritaire
        if "simba" in query.lower() and "bouillabaisse" in context.lower():
            response = """Selon le document 'simba_infos.md', Simba mange de la bouillabaisse le dimanche et pas le lundi. 

C'est un rituel hebdomadaire très important pour lui, et il refuse catégoriquement la bouillabaisse les autres jours. La recette doit être authentiquement marseillaise et servie chaude.

📚 Source: simba_infos.md (document utilisateur prioritaire)"""
            
            panel = Panel(
                response,
                title="🎯 Réponse prioritaire basée sur VOS documents",
                border_style="green"
            )
            console.print(panel)
            return True
        
        return False

def main():
    """Test principal"""
    test = NextcloudRAGTest()
    
    console.print("🚀 [bold blue]DÉMARRAGE DES TESTS[/bold blue]")
    
    # 1. Test connexion
    if not test.test_nextcloud_connection():
        console.print("❌ [red]Impossible de continuer sans connexion Nextcloud[/red]")
        return
    
    # 2. Lister les documents
    documents = test.list_documents()
    
    # 3. Test document Simba
    simba_ok = test.test_simba_document()
    
    # 4. Test ChromaDB
    chromadb_ok = test.test_chromadb()
    
    # 5. Simulation réponse
    if simba_ok:
        content = test.read_document("simba_infos.md")
        test.simulation_llm_response("Que mange Simba le dimanche?", content or "")
    
    # Résumé
    console.print("\n" + "="*50)
    console.print("📊 [bold blue]RÉSUMÉ DES TESTS[/bold blue]")
    console.print(f"   Connexion Nextcloud: {'✅' if test.test_nextcloud_connection() else '❌'}")
    console.print(f"   Documents trouvés: {'✅' if documents else '❌'} ({len(documents)} fichiers)")
    console.print(f"   Document Simba: {'✅' if simba_ok else '❌'}")
    console.print(f"   ChromaDB: {'✅' if chromadb_ok else '❌'}")
    
    if simba_ok and chromadb_ok:
        console.print("\n🏆 [bold green]SYSTÈME RAG PRIORITAIRE PRÊT![/bold green]")
        console.print("👉 [yellow]Démarrez maintenant le stack TP1 pour le test complet[/yellow]")
    else:
        console.print("\n⚠️ [yellow]Quelques problèmes détectés[/yellow]")

if __name__ == "__main__":
    main()