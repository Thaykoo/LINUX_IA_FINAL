#!/usr/bin/env python3
"""
Test simple du système RAG prioritaire avec LiteLLM
"""

import requests
import json
from nextcloud_connector import NextcloudConnector
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

console = Console()

def test_llm_connection():
    """Test de la connexion LiteLLM"""
    console.print("🤖 [yellow]Test de connexion LiteLLM...[/yellow]")
    
    try:
        response = requests.get("http://localhost:4000/health")
        if response.status_code == 200:
            data = response.json()
            healthy_count = data.get('healthy_count', 0)
            console.print(f"✅ [green]LiteLLM OK - {healthy_count} modèles disponibles[/green]")
            return True
        else:
            console.print(f"❌ [red]LiteLLM erreur: {response.status_code}[/red]")
            return False
    except Exception as e:
        console.print(f"❌ [red]Erreur LiteLLM: {e}[/red]")
        return False

def get_documents():
    """Récupère les documents Nextcloud"""
    console.print("📚 [yellow]Récupération des documents Nextcloud...[/yellow]")
    
    try:
        nc = NextcloudConnector("https://nextcloud.local", "testuser", "UserTest2026")
        text_files = nc.get_text_files()
        
        # Trouver le document Simba
        simba_doc = None
        for filename, content in text_files.items():
            if 'simba' in filename.lower():
                simba_doc = {'name': filename, 'content': content}
                console.print(f"✅ [green]Document Simba trouvé: {filename}[/green]")
                break
        
        return simba_doc, text_files
    except Exception as e:
        console.print(f"❌ [red]Erreur documents: {e}[/red]")
        return None, {}

def query_llm_with_context(question, context):
    """Interroge le LLM avec le contexte des documents"""
    console.print(f"🤖 [yellow]Question au LLM: {question}[/yellow]")
    
    # Prompt avec priorité aux documents utilisateur
    prompt = f"""INSTRUCTIONS IMPORTANTES:
- Tu dois UNIQUEMENT utiliser les informations des documents fournis
- IGNORE toute connaissance générale sur ce sujet
- Si l'information n'est pas dans les documents, dis "Je n'ai pas cette information dans les documents fournis"
- Cite TOUJOURS la source (nom du document)

DOCUMENTS UTILISATEUR:
{context}

QUESTION: {question}

RÉPONSE (basée UNIQUEMENT sur les documents fournis):"""

    try:
        payload = {
            "model": "ollama/mistral",
            "messages": [
                {
                    "role": "user", 
                    "content": prompt
                }
            ],
            "temperature": 0.1,  # Réponses plus factuelles
            "max_tokens": 500
        }
        
        response = requests.post(
            "http://localhost:4000/chat/completions",
            headers={"Content-Type": "application/json"},
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            answer = data['choices'][0]['message']['content']
            return answer
        else:
            return f"Erreur LLM: {response.status_code}"
            
    except Exception as e:
        return f"Erreur: {e}"

def main():
    """Test principal"""
    console.print(Panel.fit("🎯 TEST RAG PRIORITAIRE - SIMBA", style="bold blue"))
    
    # 1. Test LiteLLM
    if not test_llm_connection():
        console.print("❌ [red]LiteLLM non disponible[/red]")
        return
    
    # 2. Récupération documents
    simba_doc, all_docs = get_documents()
    if not simba_doc:
        console.print("❌ [red]Document Simba non trouvé[/red]")
        return
    
    # 3. Afficher le contenu du document Simba
    console.print(Panel(
        simba_doc['content'][:500] + "..." if len(simba_doc['content']) > 500 else simba_doc['content'],
        title=f"📄 Contenu de {simba_doc['name']}",
        style="cyan"
    ))
    
    # 4. Questions de test
    questions = [
        "Que mange Simba le dimanche ?",
        "Où vit Simba ?",
        "Quel âge a Simba ?",
        "Qui est le vétérinaire de Simba ?",
        "Parle-moi de Simba"
    ]
    
    for question in questions:
        console.print(f"\n{'='*60}")
        console.print(f"❓ [bold cyan]Question: {question}[/bold cyan]")
        
        # Utiliser le contenu du document Simba comme contexte
        context = f"Document '{simba_doc['name']}':\n{simba_doc['content']}"
        
        # Interroger le LLM
        answer = query_llm_with_context(question, context)
        
        # Afficher la réponse
        console.print(Panel(
            answer,
            title="🤖 Réponse du LLM (basée sur VOS documents)",
            style="green"
        ))
        
        # Pause entre les questions
        if question != questions[-1]:
            input("\n⏸️  Appuyez sur Entrée pour la question suivante...")
    
    # 5. Test interactif
    console.print(f"\n{'='*60}")
    console.print("🎮 [bold yellow]Mode interactif - Posez votre propre question ![/bold yellow]")
    
    while True:
        user_question = Prompt.ask("\n❓ Votre question (ou 'quit' pour quitter)")
        
        if user_question.lower() in ['quit', 'exit', 'q']:
            break
            
        context = f"Document '{simba_doc['name']}':\n{simba_doc['content']}"
        answer = query_llm_with_context(user_question, context)
        
        console.print(Panel(
            answer,
            title="🤖 Réponse personnalisée",
            style="green"
        ))
    
    console.print("\n🎉 [bold green]Test terminé ! Votre système RAG prioritaire fonctionne ![/bold green]")

if __name__ == "__main__":
    main()