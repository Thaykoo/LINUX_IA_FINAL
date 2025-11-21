#!/usr/bin/env python3
"""
Script pour vérifier la configuration Collabora dans Nextcloud
"""

import requests
import json
from urllib3 import disable_warnings
from urllib3.exceptions import InsecureRequestWarning

# Désactiver les warnings SSL
disable_warnings(InsecureRequestWarning)

def get_nextcloud_token():
    """Récupère un token d'authentification"""
    base_url = "https://nextcloud.local"
    
    session = requests.Session()
    session.verify = False
    
    # Récupérer la page de connexion pour obtenir le token CSRF
    try:
        login_page = session.get(f"{base_url}/login")
        if login_page.status_code == 200:
            print("✅ Page de connexion accessible")
            return session
        else:
            print(f"❌ Erreur lors de l'accès à la page de connexion: {login_page.status_code}")
            return None
    except Exception as e:
        print(f"❌ Erreur de connexion: {e}")
        return None

def check_nextcloud_status():
    """Vérifie le statut général de Nextcloud"""
    print("🔍 Vérification du statut Nextcloud")
    print("=" * 50)
    
    base_url = "https://nextcloud.local"
    
    try:
        response = requests.get(f"{base_url}/status.php", verify=False, timeout=10)
        if response.status_code == 200:
            status = response.json()
            print("✅ Nextcloud accessible")
            print(f"   Version: {status.get('version', 'N/A')}")
            print(f"   Version String: {status.get('versionstring', 'N/A')}")
            print(f"   Edition: {status.get('edition', 'N/A')}")
            print(f"   Maintenance Mode: {status.get('maintenance', 'N/A')}")
            print(f"   Needs DB Upgrade: {status.get('needsDbUpgrade', 'N/A')}")
            return True
        else:
            print(f"❌ Erreur statut: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Erreur de connexion: {e}")
        return False

def check_collabora_discovery():
    """Vérifie l'endpoint de découverte Collabora"""
    print("\n🔗 Vérification Collabora Discovery")
    print("=" * 50)
    
    base_url = "https://nextcloud.local"
    
    try:
        response = requests.get(f"{base_url}/hosting/discovery", verify=False, timeout=10)
        if response.status_code == 200:
            print("✅ Collabora Discovery accessible")
            print(f"   Content-Type: {response.headers.get('content-type', 'N/A')}")
            print(f"   Content-Length: {response.headers.get('content-length', 'N/A')} bytes")
            
            # Vérifier si c'est du XML valide
            content = response.text[:500]  # Premiers 500 caractères
            if '<?xml' in content and 'wopi-discovery' in content:
                print("✅ Document WOPI Discovery valide")
            else:
                print("⚠️  Document Discovery inattendu")
            
            return True
        else:
            print(f"❌ Erreur Discovery: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Erreur Discovery: {e}")
        return False

def check_collabora_direct():
    """Test direct de Collabora"""
    print("\n🐳 Test direct Collabora (port 9980)")
    print("=" * 50)
    
    try:
        # Test via le réseau Docker (interne)
        response = requests.get("http://collabora:9980/", timeout=5)
        print("✅ Collabora accessible via réseau Docker")
    except:
        print("⚠️  Collabora non accessible via réseau Docker")
    
    try:
        # Test via localhost
        response = requests.get("http://localhost:9980/", timeout=5)
        if response.status_code == 200:
            print("✅ Collabora accessible via localhost:9980")
        else:
            print(f"⚠️  Collabora répond avec code: {response.status_code}")
    except Exception as e:
        print(f"❌ Collabora non accessible via localhost: {e}")

def check_nginx_config():
    """Vérifie la configuration NGINX"""
    print("\n🌐 Vérification configuration NGINX")
    print("=" * 50)
    
    # Test redirection HTTP vers HTTPS
    try:
        response = requests.get("http://nextcloud.local", verify=False, allow_redirects=False)
        if response.status_code == 301:
            print("✅ Redirection HTTP → HTTPS active")
            print(f"   Location: {response.headers.get('location', 'N/A')}")
        else:
            print(f"⚠️  Redirection inattendue: {response.status_code}")
    except Exception as e:
        print(f"❌ Erreur test redirection: {e}")

def main():
    """Fonction principale"""
    print("🔍 DIAGNOSTIC COMPLET NEXTCLOUD + COLLABORA")
    print("=" * 60)
    
    # Tests principaux
    nextcloud_ok = check_nextcloud_status()
    discovery_ok = check_collabora_discovery()
    check_collabora_direct()
    check_nginx_config()
    
    print("\n" + "=" * 60)
    print("📊 RÉSUMÉ:")
    print(f"   Nextcloud: {'✅ OK' if nextcloud_ok else '❌ Erreur'}")
    print(f"   Collabora Discovery: {'✅ OK' if discovery_ok else '❌ Erreur'}")
    
    if nextcloud_ok and discovery_ok:
        print("\n✅ Infrastructure fonctionnelle !")
        print("💡 Le problème peut venir de la configuration interne de l'app Collabora Online")
        print("\n🔧 Actions suggérées:")
        print("1. Se connecter à https://nextcloud.local en tant qu'admin")
        print("2. Aller dans Apps > Bureau et productivité")
        print("3. Vérifier que 'Nextcloud Office' ou 'Collabora Online' est installé")
        print("4. Aller dans Paramètres > Administration > Collabora Online")
        print("5. Configurer l'URL: https://nextcloud.local:9980")
    else:
        print("\n❌ Problèmes détectés dans l'infrastructure")

if __name__ == "__main__":
    main()