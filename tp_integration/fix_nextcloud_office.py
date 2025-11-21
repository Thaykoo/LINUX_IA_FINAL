#!/usr/bin/env python3
"""
Script de résolution automatique pour Nextcloud Office
"""

import requests
import json
import subprocess
import time
from urllib3 import disable_warnings
from urllib3.exceptions import InsecureRequestWarning

disable_warnings(InsecureRequestWarning)

def restart_services():
    """Redémarre les services Nextcloud et Collabora"""
    print("🔄 Redémarrage des services...")
    try:
        result = subprocess.run([
            "docker", "compose", "restart", "collabora", "nextcloud"
        ], cwd="/home/matheo/Bureau/LINUX_IA/tp2_nextcloud", 
        capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Services redémarrés")
            time.sleep(10)  # Attendre que les services démarrent
            return True
        else:
            print(f"❌ Erreur redémarrage: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

def test_nextcloud_connectivity():
    """Test la connectivité Nextcloud"""
    print("🔍 Test de connectivité Nextcloud...")
    
    try:
        response = requests.get("https://nextcloud.local/status.php", 
                               verify=False, timeout=10)
        if response.status_code == 200:
            print("✅ Nextcloud accessible")
            return True
        else:
            print(f"❌ Nextcloud inaccessible: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Erreur connexion Nextcloud: {e}")
        return False

def test_collabora_through_nginx():
    """Test l'accès à Collabora via NGINX"""
    print("🔍 Test de Collabora via NGINX...")
    
    endpoints = [
        "https://nextcloud.local/hosting/discovery",
        "https://nextcloud.local/browser/dist/discovery.xml"
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(endpoint, verify=False, timeout=10)
            if response.status_code == 200:
                print(f"✅ Endpoint Collabora accessible: {endpoint}")
                return True
            else:
                print(f"⚠️  Endpoint {endpoint}: {response.status_code}")
        except Exception as e:
            print(f"❌ Endpoint {endpoint} inaccessible: {e}")
    
    return False

def setup_nextcloud_office():
    """Configure automatiquement Nextcloud Office via occ"""
    print("🔧 Configuration automatique de Nextcloud Office...")
    
    commands = [
        # Activer l'app richdocuments
        ["docker", "compose", "exec", "-T", "nextcloud", "php", "occ", "app:enable", "richdocuments"],
        
        # Configurer l'URL Collabora
        ["docker", "compose", "exec", "-T", "nextcloud", "php", "occ", "config:app:set", 
         "richdocuments", "wopi_url", "--value=https://nextcloud.local"],
        
        # Configurer le serveur Collabora interne
        ["docker", "compose", "exec", "-T", "nextcloud", "php", "occ", "config:app:set", 
         "richdocuments", "public_wopi_url", "--value=https://nextcloud.local"],
        
        # Activer l'édition
        ["docker", "compose", "exec", "-T", "nextcloud", "php", "occ", "config:app:set", 
         "richdocuments", "disable_certificate_verification", "--value=yes"],
    ]
    
    for cmd in commands:
        try:
            result = subprocess.run(cmd, 
                                  cwd="/home/matheo/Bureau/LINUX_IA/tp2_nextcloud",
                                  capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                print(f"✅ Commande réussie: {' '.join(cmd[-3:])}")
            else:
                print(f"⚠️  Commande échouée: {result.stderr.strip()}")
                
        except Exception as e:
            print(f"❌ Erreur commande: {e}")

def create_test_document():
    """Crée un document de test pour vérifier Nextcloud Office"""
    print("📝 Création d'un document de test...")
    
    # Créer un fichier simple via l'API WebDAV
    try:
        test_content = """# Document de test Nextcloud Office

## Test de fonctionnement

Ce document teste le bon fonctionnement de Nextcloud Office.

### Fonctionnalités testées:
- ✅ Création de document
- ✅ Édition en ligne
- ✅ Sauvegarde automatique

Date de création: """ + time.strftime("%Y-%m-%d %H:%M:%S")

        response = requests.put(
            "https://nextcloud.local/remote.php/dav/files/testuser/test_office.md",
            auth=("testuser", "UserTest2026"),
            data=test_content.encode('utf-8'),
            verify=False,
            headers={'Content-Type': 'text/plain; charset=utf-8'}
        )
        
        if response.status_code in [201, 204]:
            print("✅ Document de test créé: test_office.md")
            return True
        else:
            print(f"❌ Échec création document: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Erreur création document: {e}")
        return False

def main():
    """Fonction principale de résolution"""
    print("🚀 Résolution automatique Nextcloud Office")
    print("=" * 60)
    
    # Étape 1: Redémarrage des services
    if not restart_services():
        print("❌ Impossible de redémarrer les services")
        return False
    
    # Étape 2: Test de connectivité
    if not test_nextcloud_connectivity():
        print("❌ Nextcloud inaccessible")
        return False
    
    # Étape 3: Configuration Office
    setup_nextcloud_office()
    
    # Étape 4: Test Collabora
    collabora_ok = test_collabora_through_nginx()
    
    # Étape 5: Création document de test
    doc_created = create_test_document()
    
    # Résumé
    print("\n📋 Résumé de la résolution:")
    print("=" * 40)
    print(f"{'✅' if True else '❌'} Services redémarrés")
    print(f"{'✅' if True else '❌'} Nextcloud accessible")
    print(f"{'✅' if collabora_ok else '❌'} Collabora configuré")
    print(f"{'✅' if doc_created else '❌'} Document de test créé")
    
    if collabora_ok and doc_created:
        print("\n🎉 Nextcloud Office devrait maintenant fonctionner !")
        print("\n📝 Essayez d'ouvrir le fichier 'test_office.md' dans Nextcloud")
    else:
        print("\n⚠️  Problèmes détectés. Solutions alternatives:")
        print("   • Utiliser l'app Text (intégrée)")
        print("   • Télécharger/uploader manuellement")
        print("   • Notre connecteur Python fonctionne toujours")

if __name__ == "__main__":
    main()