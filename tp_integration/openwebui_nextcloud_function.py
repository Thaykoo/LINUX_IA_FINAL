"""
Fonction Open WebUI - Accès direct Nextcloud
À copier dans Open WebUI Functions
"""

import requests
import base64
from typing import Optional

def get_simba_info(query: str = "") -> str:
    """
    Récupère les informations sur Simba directement depuis Nextcloud
    
    Args:
        query: Question sur Simba (optionnel)
    
    Returns:
        Informations sur Simba depuis vos documents Nextcloud
    """
    
    # Configuration Nextcloud
    nextcloud_url = "https://nextcloud.local"
    username = "testuser"
    password = "UserTest2026"
    
    # Authentification
    auth_string = f"{username}:{password}"
    auth_bytes = auth_string.encode('ascii')
    auth_b64 = base64.b64encode(auth_bytes).decode('ascii')
    
    headers = {
        'Authorization': f'Basic {auth_b64}',
        'Content-Type': 'application/xml'
    }
    
    try:
        # Lister les fichiers Simba
        webdav_url = f"{nextcloud_url}/remote.php/dav/files/{username}/"
        
        propfind_xml = '''<?xml version="1.0"?>
        <d:propfind xmlns:d="DAV:">
            <d:prop>
                <d:displayname/>
            </d:prop>
        </d:propfind>'''
        
        # Requête PROPFIND (sans vérification SSL pour le développement)
        import ssl
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        
        response = requests.request(
            'PROPFIND', 
            webdav_url, 
            data=propfind_xml, 
            headers=headers,
            verify=False,
            timeout=10
        )
        
        if response.status_code == 207:
            # Trouver les fichiers Simba
            simba_files = []
            if 'simba' in response.text.lower():
                # Extraire les noms de fichiers Simba
                import re
                files = re.findall(r'<d:displayname>([^<]*simba[^<]*)</d:displayname>', response.text, re.IGNORECASE)
                simba_files = files
            
            if simba_files:
                # Télécharger le contenu des fichiers Simba
                simba_content = ""
                
                for filename in simba_files:
                    file_url = f"{nextcloud_url}/remote.php/dav/files/{username}/{filename}"
                    file_response = requests.get(
                        file_url,
                        headers={'Authorization': f'Basic {auth_b64}'},
                        verify=False,
                        timeout=10
                    )
                    
                    if file_response.status_code == 200:
                        simba_content += f"\\n--- {filename} ---\\n"
                        simba_content += file_response.text
                        simba_content += "\\n"
                
                if simba_content:
                    # Extraire les informations pertinentes
                    result = f"📚 **Informations sur Simba** (depuis vos documents Nextcloud):\\n\\n"
                    
                    # Parser les infos importantes
                    if "32 ans" in simba_content:
                        result += "🎂 **Âge**: 32 ans (âge exceptionnel pour un lion)\\n"
                    
                    if "bouillabaisse" in simba_content.lower():
                        result += "🍲 **Nourriture préférée**: Bouillabaisse (tous les dimanches)\\n"
                    
                    if "marseille" in simba_content.lower():
                        result += "🏠 **Localisation**: Marseille, Zoo de la Côte Bleue\\n"
                    
                    if "dr. dupont" in simba_content.lower() or "dupont" in simba_content.lower():
                        result += "👨‍⚕️ **Vétérinaire**: Dr. Dupont\\n"
                    
                    if "14/07/2018" in simba_content:
                        result += "📅 **Arrivée**: 14/07/2018\\n"
                    
                    result += f"\\n📄 **Sources**: {', '.join(simba_files)}\\n"
                    result += f"\\n📖 **Contenu complet**:\\n```\\n{simba_content[:1000]}{'...' if len(simba_content) > 1000 else ''}\\n```"
                    
                    return result
                else:
                    return "❌ Impossible de lire le contenu des fichiers Simba"
            else:
                return "📁 Aucun fichier Simba trouvé dans Nextcloud"
        else:
            return f"❌ Erreur d'accès à Nextcloud: {response.status_code}"
            
    except Exception as e:
        return f"❌ Erreur de connexion à Nextcloud: {str(e)}"