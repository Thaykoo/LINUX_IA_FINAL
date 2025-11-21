#!/usr/bin/env python3
"""
Script de diagnostic et résolution pour Nextcloud Office
"""

import requests
import json
from urllib3 import disable_warnings
from urllib3.exceptions import InsecureRequestWarning

# Désactiver les warnings SSL
disable_warnings(InsecureRequestWarning)

def check_nextcloud_office_config():
    """Vérifie la configuration de Nextcloud Office"""
    print("🔍 Diagnostic Nextcloud Office")
    print("=" * 50)
    
    base_url = "https://nextcloud.local"
    username = "testuser"
    password = "UserTest2026"
    
    session = requests.Session()
    session.verify = False
    session.auth = (username, password)
    
    # 1. Test de base de l'API Nextcloud
    try:
        capabilities_url = f"{base_url}/ocs/v1.php/cloud/capabilities"
        response = session.get(capabilities_url, params={'format': 'json'})
        
        if response.status_code == 200:
            print("✅ API Nextcloud accessible")
            data = response.json()
            
            # Vérifier les capacités Office
            capabilities = data.get('ocs', {}).get('data', {}).get('capabilities', {})
            
            # Vérifier Collabora/COOL
            if 'richdocuments' in capabilities:
                print("✅ App Collabora Online (richdocuments) détectée")
                collabora_config = capabilities['richdocuments']
                print(f"   Version: {collabora_config.get('version', 'N/A')}")
                
                # URL Collabora
                collabora_url = collabora_config.get('collabora', {}).get('convert_to', '')
                if collabora_url:
                    print(f"   URL Collabora: {collabora_url}")
                else:
                    print("⚠️  URL Collabora non configurée")
            else:
                print("❌ App Collabora Online non trouvée")
            
            # Vérifier d'autres apps Office
            office_apps = ['onlyoffice', 'documentserver_community']
            for app in office_apps:
                if app in capabilities:
                    print(f"✅ App {app} détectée")
                    
        else:
            print(f"❌ Erreur API: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Erreur de connexion: {e}")
    
    # 2. Test de connectivité Collabora
    print("\n🔗 Test de connectivité Collabora...")
    try:
        collabora_url = f"{base_url}:9980"
        response = session.get(collabora_url, timeout=5)
        if response.status_code == 200:
            print("✅ Collabora accessible directement")
        else:
            print(f"⚠️  Collabora répond avec le code: {response.status_code}")
    except Exception as e:
        print(f"❌ Collabora non accessible: {e}")
    
    # 3. Vérifier les apps installées
    print("\n📱 Apps Nextcloud installées...")
    try:
        apps_url = f"{base_url}/ocs/v1.php/cloud/apps"
        response = session.get(apps_url, params={'format': 'json'})
        
        if response.status_code == 200:
            data = response.json()
            apps = data.get('ocs', {}).get('data', {}).get('apps', [])
            
            office_related_apps = [app for app in apps if any(keyword in app.lower() 
                                 for keyword in ['office', 'collabora', 'onlyoffice', 'richdocuments', 'text'])]
            
            if office_related_apps:
                print("📋 Apps liées à Office:")
                for app in office_related_apps:
                    print(f"   • {app}")
            else:
                print("❌ Aucune app Office détectée")
                
    except Exception as e:
        print(f"❌ Erreur lors de la vérification des apps: {e}")

def suggest_fixes():
    """Suggère des corrections"""
    print("\n🔧 Solutions suggérées:")
    print("=" * 50)
    
    solutions = [
        "1. 📱 Installer/Réactiver Collabora Online:",
        "   - Aller dans Apps > Bureau et productivité",
        "   - Installer 'Collabora Online'",
        "",
        "2. 🔧 Vérifier la configuration Collabora:",
        "   - Administration > Collabora Online",
        "   - URL du serveur: https://nextcloud.local:9980",
        "",
        "3. 🐳 Redémarrer les conteneurs:",
        "   cd /home/matheo/Bureau/LINUX_IA/tp2_nextcloud",
        "   docker compose restart collabora",
        "   docker compose restart nextcloud",
        "",
        "4. 🌐 Vider le cache du navigateur:",
        "   - Ctrl+Shift+R pour recharger",
        "   - Vider le cache du navigateur",
        "",
        "5. 🔒 Vérifier les certificats SSL:",
        "   - Accepter les certificats auto-signés",
        "   - Aller sur https://nextcloud.local:9980",
        "",
        "6. 📝 Alternative - Utiliser l'app Text:",
        "   - Plus simple pour les fichiers Markdown",
        "   - Intégrée par défaut dans Nextcloud"
    ]
    
    for solution in solutions:
        print(solution)

def main():
    """Fonction principale"""
    print("🏥 Diagnostic Nextcloud Office")
    print("Analyse des problèmes de chargement de documents\n")
    
    try:
        check_nextcloud_office_config()
        suggest_fixes()
        
        print("\n💡 Note importante:")
        print("L'erreur 'Échec du chargement du document' affecte uniquement")
        print("l'interface web de Nextcloud Office. Notre connecteur Python")
        print("et le système RAG continuent de fonctionner normalement.")
        
    except Exception as e:
        print(f"❌ Erreur lors du diagnostic: {e}")

if __name__ == "__main__":
    main()