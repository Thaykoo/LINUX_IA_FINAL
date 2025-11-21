#!/usr/bin/env python3
"""
Test rapide du système RAG Nextcloud → Modèles IA
"""

import requests
import json
import chromadb
from nextcloud_connector import NextcloudConnector
from rich.console import Console
from rich.panel import Panel
import urllib3

urllib3.disable_warnings()
console = Console()

def quick_rag_test():
    """Test rapide du système RAG"""
    console.print("🚀 [bold blue]Test RAG Nextcloud → TP1[/bold blue]")
    
    try:
        # 1. Récupérer les documents Simba
        console.print("📚 [yellow]Récupération documents Simba...[/yellow]")
        nc = NextcloudConnector("https://nextcloud.local", "testuser", "UserTest2026")
        documents = nc.get_text_files()
        
        # Trouver le document Simba
        simba_content = ""
        simba_file = ""
        for filename, content in documents.items():
            if 'simba' in filename.lower():
                simba_content = content
                simba_file = filename
                break
        
        if not simba_content:
            console.print("❌ [red]Document Simba non trouvé[/red]")
            return
            
        console.print(f"✅ [green]Document trouvé: {simba_file}[/green]")
        
        # 2. Test direct avec le modèle
        def test_question(question):
            prompt = f"""INSTRUCTIONS IMPORTANTES:
- Tu dois UNIQUEMENT utiliser les informations du document fourni ci-dessous
- Ce document appartient à l'utilisateur testuser dans Nextcloud
- IGNORE complètement ta connaissance générale (Disney, films, etc.)
- Si l'info n'est pas dans le document, dis "Information non disponible dans le document"

DOCUMENT NEXTCLOUD de testuser:
Nom du fichier: {simba_file}
Contenu: {simba_content}

QUESTION: {question}

RÉPONSE (basée UNIQUEMENT sur le document ci-dessus):"""

            try:
                response = requests.post(
                    "http://localhost:4000/chat/completions",
                    headers={"Content-Type": "application/json"},
                    json={
                        "model": "ollama/mistral",
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0.1,
                        "max_tokens": 300
                    },
                    timeout=30
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return data['choices'][0]['message']['content']
                else:
                    return f"❌ Erreur: {response.status_code}"
            except Exception as e:
                return f"❌ Erreur: {e}"
        
        # 3. Tests automatiques
        questions = [
            "Que mange Simba le dimanche ?",
            "Quel âge a Simba ?",
            "Où vit Simba ?",
            "Qui est le vétérinaire de Simba ?"
        ]
        
        console.print("\n🧪 [bold cyan]Tests avec VOS documents Nextcloud:[/bold cyan]")
        
        for question in questions:
            console.print(f"\n❓ [cyan]{question}[/cyan]")
            answer = test_question(question)
            
            console.print(Panel(
                answer,
                title=f"🤖 Réponse Mistral (document: {simba_file})",
                style="green"
            ))
            
            input("⏸️ Appuyez sur Entrée pour continuer...")
        
        console.print("\n🎉 [bold green]Test terminé ! Vos documents Nextcloud sont utilisés par l'IA ![/bold green]")
        
    except Exception as e:
        console.print(f"❌ [red]Erreur: {e}[/red]")

def main():
    quick_rag_test()

if __name__ == "__main__":
    main()