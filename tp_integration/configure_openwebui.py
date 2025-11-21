#!/usr/bin/env python3
"""
Configuration Open WebUI pour accéder aux documents Nextcloud
"""

import requests
import json
from rich.console import Console
from rich.panel import Panel

console = Console()

def configure_openwebui_rag():
    """Configure Open WebUI pour utiliser les documents Nextcloud"""
    
    console.print("🔧 [yellow]Configuration Open WebUI + Nextcloud...[/yellow]")
    
    # URL Open WebUI
    openwebui_url = "http://localhost:3000"
    
    # Configuration du prompt système pour Open WebUI
    system_prompt = """Tu es un assistant intelligent qui a accès aux documents personnels de l'utilisateur via Nextcloud.

RÈGLES IMPORTANTES:
1. Utilise TOUJOURS les informations des documents Nextcloud de l'utilisateur en priorité
2. Si une information est dans les documents de l'utilisateur, utilise CELLE-CI et ignore ta connaissance générale
3. Pour les questions sur Simba, utilise UNIQUEMENT les informations des documents de l'utilisateur (âge, lieu, nourriture, vétérinaire)
4. Cite TOUJOURS la source (nom du fichier Nextcloud)
5. Si l'info n'est pas dans les documents utilisateur, dis "Cette information n'est pas disponible dans vos documents Nextcloud"

CONTEXTE: L'utilisateur a des documents dans Nextcloud (compte: testuser) qui contiennent des informations prioritaires.
Ces documents sont automatiquement indexés et recherchables.

Réponds toujours en priorisant les documents personnels de l'utilisateur."""

    # Instructions pour l'utilisateur
    console.print(Panel(
        f"""📋 CONFIGURATION OPEN WEBUI POUR VOS DOCUMENTS NEXTCLOUD

🎯 ÉTAPES DE CONFIGURATION:

1. **Allez sur Open WebUI**: http://localhost:3000

2. **Créez un Assistant personnalisé**:
   - Cliquez sur "+" ou "Nouveau Chat"
   - Paramètres → "Assistant" ou "System Prompt" 
   
3. **Copiez ce prompt système**:

{system_prompt}

4. **Modèle recommandé**: mistral ou llama3

5. **Testez avec ces questions**:
   - "Que mange Simba le dimanche ?"
   - "Quel âge a Simba ?"
   - "Où vit Simba ?"

🎉 RÉSULTAT ATTENDU:
Le modèle utilisera vos documents Nextcloud en priorité !
(Simba mange de la bouillabaisse à 32 ans à Marseille - selon VOS docs)""",
        title="🤖 Configuration Open WebUI",
        style="cyan"
    ))

def main():
    configure_openwebui_rag()
    
    console.print("\n🚀 [bold green]Configuration prête ![/bold green]")
    console.print("👉 [yellow]Allez maintenant sur http://localhost:3000 et configurez l'assistant[/yellow]")

if __name__ == "__main__":
    main()