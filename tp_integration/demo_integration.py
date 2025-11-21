#!/usr/bin/env python3
"""
Démo interactive de l'intégration Nextcloud + RAG + LLM
Interface simple pour tester l'intégration TP1 + TP2
"""

import os
import sys
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table
from rich import print as rprint
from pathlib import Path

# Import des modules d'intégration
try:
    from nextcloud_connector import NextcloudConnector
    from nextcloud_rag import NextcloudRAG
except ImportError as e:
    print(f"❌ Erreur d'import: {e}")
    sys.exit(1)

console = Console()

class NextcloudRAGDemo:
    """Interface de démonstration pour l'intégration"""
    
    def __init__(self):
        self.console = Console()
        self.rag = None
        
        # Configuration par défaut
        self.config = {
            "nextcloud_url": "https://nextcloud.local",
            "username": "testuser", 
            "password": "UserTest2026",
            "openai_api_key": "fake-key-for-litellm",
            "model": "gpt-3.5-turbo"
        }
    
    def show_banner(self):
        """Affiche la bannière de démarrage"""
        banner = """
    ┌─────────────────────────────────────────────────────────────┐
    │                                                             │
    │           🔗 INTÉGRATION TP1 + TP2 🔗                       │
    │                                                             │  
    │       Nextcloud (TP2) ←→ RAG + LLM (TP1)                    │
    │                                                             │
    │   📚 Les documents Nextcloud deviennent intelligents ! 🤖   │
    │                                                             │
    └─────────────────────────────────────────────────────────────┘
        """
        console.print(banner, style="bold blue")
    
    def test_nextcloud_connection(self):
        """Test la connexion à Nextcloud"""
        console.print("\n🔍 [bold yellow]Test de connexion Nextcloud...[/bold yellow]")
        
        nc = NextcloudConnector(
            self.config["nextcloud_url"],
            self.config["username"], 
            self.config["password"]
        )
        
        if nc.test_connection():
            console.print("✅ [bold green]Connexion Nextcloud réussie ![/bold green]")
            
            # Liste des fichiers
            files = nc.list_files()
            if files:
                table = Table(title="📋 Fichiers dans Nextcloud")
                table.add_column("Nom", style="cyan")
                table.add_column("Taille", style="magenta")
                table.add_column("Type", style="green")
                
                for file_info in files[:10]:  # Limite à 10 fichiers
                    table.add_row(
                        file_info.get('name', 'N/A'),
                        f"{file_info.get('size', 0)} bytes",
                        file_info.get('type', 'N/A')
                    )
                
                console.print(table)
            return True
        else:
            console.print("❌ [bold red]Échec de la connexion Nextcloud[/bold red]")
            return False
    
    def initialize_rag(self):
        """Initialise le RAG avec Nextcloud"""
        console.print("\n🚀 [bold yellow]Initialisation du RAG...[/bold yellow]")
        
        try:
            self.rag = NextcloudRAG(
                self.config["nextcloud_url"],
                self.config["username"],
                self.config["password"], 
                self.config["openai_api_key"],
                self.config["model"]
            )
            console.print("✅ [bold green]RAG initialisé ![/bold green]")
            return True
        except Exception as e:
            console.print(f"❌ [bold red]Erreur d'initialisation RAG: {e}[/bold red]")
            return False
    
    def sync_documents(self):
        """Synchronise les documents Nextcloud"""
        if not self.rag:
            console.print("❌ [bold red]RAG non initialisé[/bold red]")
            return False
        
        console.print("\n🔄 [bold yellow]Synchronisation des documents...[/bold yellow]")
        
        if self.rag.sync_documents():
            info = self.rag.get_collection_info()
            console.print(f"✅ [bold green]{info.get('document_count', 0)} documents indexés[/bold green]")
            return True
        else:
            console.print("❌ [bold red]Échec de la synchronisation[/bold red]")
            return False
    
    def interactive_chat(self):
        """Mode chat interactif"""
        if not self.rag:
            console.print("❌ [bold red]RAG non initialisé[/bold red]")
            return
        
        console.print("\n💬 [bold blue]Mode Chat Interactif[/bold blue]")
        console.print("[dim]Tapez 'quit' pour quitter, 'help' pour l'aide[/dim]")
        
        while True:
            try:
                question = Prompt.ask("\n[bold cyan]❓ Votre question")
                
                if question.lower() in ['quit', 'exit', 'q']:
                    console.print("👋 [bold yellow]Au revoir ![/bold yellow]")
                    break
                elif question.lower() == 'help':
                    self.show_help()
                    continue
                elif question.lower() == 'sync':
                    self.sync_documents()
                    continue
                
                # Traitement de la question
                console.print(f"\n🤔 [bold yellow]Recherche dans les documents Nextcloud...[/bold yellow]")
                
                answer = self.rag.query(question)
                
                # Affichage de la réponse
                panel = Panel(
                    answer,
                    title="🤖 Réponse du LLM",
                    title_align="left",
                    border_style="green"
                )
                console.print(panel)
                
            except KeyboardInterrupt:
                console.print("\n👋 [bold yellow]Au revoir ![/bold yellow]")
                break
            except Exception as e:
                console.print(f"❌ [bold red]Erreur: {e}[/bold red]")
    
    def show_help(self):
        """Affiche l'aide"""
        help_text = """
[bold blue]Commandes disponibles:[/bold blue]

• [bold cyan]sync[/bold cyan] - Resynchronise les documents Nextcloud
• [bold cyan]help[/bold cyan] - Affiche cette aide
• [bold cyan]quit[/bold cyan] - Quitte l'application

[bold blue]Exemples de questions:[/bold blue]

• "Que contiennent mes documents ?"
• "Résume les fichiers README"
• "Quelles sont les informations principales ?"
• "Recherche des informations sur [sujet]"
        """
        console.print(Panel(help_text, title="📖 Aide", border_style="blue"))
    
    def run(self):
        """Lance la démonstration complète"""
        self.show_banner()
        
        # Étape 1: Test connexion Nextcloud
        if not self.test_nextcloud_connection():
            console.print("\n❌ [bold red]Impossible de continuer sans connexion Nextcloud[/bold red]")
            return
        
        # Étape 2: Initialisation RAG
        if not self.initialize_rag():
            console.print("\n❌ [bold red]Impossible de continuer sans RAG[/bold red]")
            return
        
        # Étape 3: Synchronisation
        if not self.sync_documents():
            console.print("\n⚠️  [bold yellow]Poursuite sans documents synchronisés[/bold yellow]")
        
        # Étape 4: Chat interactif
        self.interactive_chat()

def main():
    """Point d'entrée principal"""
    demo = NextcloudRAGDemo()
    demo.run()

if __name__ == "__main__":
    main()