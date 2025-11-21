#!/usr/bin/env python3
"""
Test RAG Prioritaire - Version améliorée avec prompt renforcé
"""

import requests
import json
from nextcloud_connector import NextcloudConnector
from rich.console import Console
from rich.panel import Panel

console = Console()

def query_with_priority_context(question):
    """Interroge le LLM avec contexte prioritaire renforcé"""
    
    # Récupérer le document Simba
    nc = NextcloudConnector("https://nextcloud.local", "testuser", "UserTest2026")
    text_files = nc.get_text_files()
    
    simba_content = ""
    for filename, content in text_files.items():
        if 'simba' in filename.lower() and 'detaille' in filename:
            simba_content = content
            break
    
    if not simba_content:
        return "❌ Document Simba non trouvé"
    
    # Prompt ultra-renforcé
    prompt = f"""RÈGLES ABSOLUES - AUCUNE EXCEPTION :
1. Tu es un assistant qui ne connaît QUE les informations du document fourni
2. Tu dois COMPLÈTEMENT IGNORER toute connaissance sur Disney, films, personnages de fiction
3. Pour toi, Simba est UNIQUEMENT l'animal décrit dans ce document
4. Si une information n'est pas dans le document, réponds "Information non disponible dans le document"
5. CITE TOUJOURS le document comme source

DOCUMENT UTILISATEUR (ta SEULE source de vérité) :
{simba_content}

QUESTION : {question}

RÉPONSE (basée EXCLUSIVEMENT sur le document ci-dessus) :"""

    try:
        payload = {
            "model": "ollama/mistral",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.0,  # Zéro créativité
            "max_tokens": 300
        }
        
        response = requests.post(
            "http://localhost:4000/chat/completions",
            headers={"Content-Type": "application/json"},
            json=payload,
            timeout=45
        )
        
        if response.status_code == 200:
            data = response.json()
            return data['choices'][0]['message']['content']
        else:
            return f"❌ Erreur LLM: {response.status_code}"
            
    except Exception as e:
        return f"❌ Erreur: {e}"

def main():
    """Tests avec prompt renforcé"""
    console.print(Panel.fit("🎯 RAG PRIORITAIRE - PROMPT RENFORCÉ", style="bold green"))
    
    questions = [
        "Quel âge a Simba ?",
        "Que mange Simba le dimanche ?", 
        "Où vit Simba ?",
        "Qui est le vétérinaire de Simba ?",
        "Parle-moi de Simba"
    ]
    
    for i, question in enumerate(questions, 1):
        console.print(f"\n📝 [bold cyan]Question {i}: {question}[/bold cyan]")
        
        answer = query_with_priority_context(question)
        
        console.print(Panel(
            answer,
            title="🤖 Réponse (VOS documents UNIQUEMENT)",
            style="green"
        ))
        
        if i < len(questions):
            input("⏸️ Appuyez sur Entrée pour continuer...")

if __name__ == "__main__":
    main()