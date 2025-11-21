#!/usr/bin/env python3
"""
Connecteur Nextcloud pour récupérer les documents
Ce module permet de se connecter à Nextcloud et récupérer les fichiers texte
"""

import requests
import json
import base64
from typing import List, Dict, Optional
import urllib3
import os
from pathlib import Path
from docx import Document
from io import BytesIO

# Désactiver les warnings SSL pour le développement local
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class NextcloudConnector:
    """Connecteur pour l'API Nextcloud"""
    
    def __init__(self, base_url: str, username: str, password: str):
        """
        Initialise le connecteur Nextcloud
        
        Args:
            base_url: URL de base de Nextcloud (ex: https://nextcloud.local)
            username: Nom d'utilisateur Nextcloud
            password: Mot de passe Nextcloud
        """
        self.base_url = base_url.rstrip('/')
        self.username = username
        self.password = password
        self.session = requests.Session()
        self.session.verify = False  # Pour le développement local
        
        # Configuration de l'authentification
        auth_string = f"{username}:{password}"
        auth_bytes = auth_string.encode('ascii')
        auth_b64 = base64.b64encode(auth_bytes).decode('ascii')
        self.session.headers.update({
            'Authorization': f'Basic {auth_b64}',
            'OCS-APIRequest': 'true',
            'Content-Type': 'application/json'
        })
    
    def test_connection(self) -> bool:
        """Test la connexion à Nextcloud"""
        try:
            url = f"{self.base_url}/ocs/v1.php/cloud/capabilities"
            response = self.session.get(url, params={'format': 'json'})
            return response.status_code == 200
        except Exception as e:
            print(f"Erreur de connexion: {e}")
            return False
    
    def list_files(self, path: str = "/") -> List[Dict]:
        """
        Liste les fichiers dans un dossier Nextcloud
        
        Args:
            path: Chemin du dossier (par défaut racine)
            
        Returns:
            Liste des fichiers avec leurs métadonnées
        """
        try:
            url = f"{self.base_url}/remote.php/dav/files/{self.username}{path}"
            
            # Requête PROPFIND pour lister les fichiers
            propfind_data = '''<?xml version="1.0"?>
            <d:propfind xmlns:d="DAV:" xmlns:oc="http://owncloud.org/ns">
                <d:prop>
                    <d:displayname/>
                    <d:getcontenttype/>
                    <d:getcontentlength/>
                    <d:getlastmodified/>
                    <oc:fileid/>
                </d:prop>
            </d:propfind>'''
            
            headers = {'Content-Type': 'application/xml'}
            response = self.session.request('PROPFIND', url, data=propfind_data, headers=headers)
            
            if response.status_code == 207:  # Multi-Status
                return self._parse_propfind_response(response.text)
            else:
                print(f"Erreur lors de la liste des fichiers: {response.status_code}")
                return []
                
        except Exception as e:
            print(f"Erreur lors de la récupération des fichiers: {e}")
            return []
    
    def download_file(self, file_path: str) -> Optional[bytes]:
        """
        Télécharge un fichier depuis Nextcloud
        
        Args:
            file_path: Chemin du fichier à télécharger
            
        Returns:
            Contenu du fichier en bytes ou None si erreur
        """
        try:
            url = f"{self.base_url}/remote.php/dav/files/{self.username}{file_path}"
            response = self.session.get(url)
            
            if response.status_code == 200:
                return response.content
            else:
                print(f"Erreur lors du téléchargement: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"Erreur lors du téléchargement: {e}")
            return None
    
    def get_text_files(self) -> Dict[str, str]:
        """
        Récupère tous les fichiers texte depuis Nextcloud
        
        Returns:
            Dictionnaire {nom_fichier: contenu_texte}
        """
        text_files = {}
        files = self.list_files()
        
        # Extensions de fichiers texte supportées
        text_extensions = {'.txt', '.md', '.doc', '.docx', '.pdf', '.rtf'}
        
        for file_info in files:
            file_name = file_info.get('name', '')
            file_path = file_info.get('path', '')
            
            if file_name and any(file_name.lower().endswith(ext) for ext in text_extensions):
                print(f"📄 Téléchargement de: {file_name}")
                
                content = self.download_file(file_path)
                if content:
                    text_content = self._extract_text_content(file_name, content)
                    if text_content:
                        text_files[file_name] = text_content
                        print(f"✅ {file_name} récupéré ({len(text_content)} caractères)")
                    else:
                        print(f"❌ Impossible d'extraire le texte de {file_name}")
        
        return text_files
    
    def _extract_text_content(self, file_name: str, content: bytes) -> Optional[str]:
        """
        Extrait le texte d'un fichier selon son extension
        
        Args:
            file_name: Nom du fichier
            content: Contenu binaire du fichier
            
        Returns:
            Texte extrait ou None si erreur
        """
        file_ext = Path(file_name).suffix.lower()
        
        try:
            if file_ext == '.docx':
                # Traitement des fichiers Word .docx
                return self._extract_docx_text(content)
            elif file_ext in ['.txt', '.md', '.rtf']:
                # Fichiers texte simples
                try:
                    return content.decode('utf-8')
                except UnicodeDecodeError:
                    # Fallback en latin-1
                    return content.decode('latin-1')
            elif file_ext == '.pdf':
                # Pour les PDF, on garde l'ancien comportement (décodage brut)
                # TODO: Ajouter PyPDF2 pour une meilleure extraction PDF
                try:
                    return content.decode('latin-1')
                except UnicodeDecodeError:
                    return content.decode('utf-8', errors='ignore')
            else:
                # Extension non supportée, essai de décodage basique
                try:
                    return content.decode('utf-8')
                except UnicodeDecodeError:
                    return content.decode('latin-1')
                    
        except Exception as e:
            print(f"❌ Erreur lors de l'extraction de {file_name}: {e}")
            return None
    
    def _extract_docx_text(self, content: bytes) -> str:
        """
        Extrait le texte d'un fichier Word .docx
        
        Args:
            content: Contenu binaire du fichier .docx
            
        Returns:
            Texte extrait
        """
        try:
            # Créer un objet BytesIO à partir du contenu
            docx_stream = BytesIO(content)
            
            # Ouvrir le document Word
            doc = Document(docx_stream)
            
            # Extraire le texte de tous les paragraphes
            text_parts = []
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():  # Ignorer les paragraphes vides
                    text_parts.append(paragraph.text)
            
            # Joindre tous les paragraphes avec des sauts de ligne
            full_text = '\n'.join(text_parts)
            
            return full_text
            
        except Exception as e:
            print(f"❌ Erreur lors de la lecture du fichier Word: {e}")
            return ""
    
    def _parse_propfind_response(self, xml_response: str) -> List[Dict]:
        """Parse la réponse XML PROPFIND"""
        import xml.etree.ElementTree as ET
        
        files = []
        try:
            root = ET.fromstring(xml_response)
            
            for response in root.findall('.//{DAV:}response'):
                href = response.find('.//{DAV:}href')
                propstat = response.find('.//{DAV:}propstat')
                
                if href is not None and propstat is not None:
                    prop = propstat.find('.//{DAV:}prop')
                    if prop is not None:
                        file_info = {
                            'path': href.text.split('/files/' + self.username)[-1] if href.text else '',
                            'name': '',
                            'type': '',
                            'size': 0
                        }
                        
                        # Extraire le nom du fichier
                        displayname = prop.find('.//{DAV:}displayname')
                        if displayname is not None and displayname.text:
                            file_info['name'] = displayname.text
                        
                        # Type de contenu
                        contenttype = prop.find('.//{DAV:}getcontenttype')
                        if contenttype is not None and contenttype.text:
                            file_info['type'] = contenttype.text
                        
                        # Taille
                        contentlength = prop.find('.//{DAV:}getcontentlength')
                        if contentlength is not None and contentlength.text:
                            file_info['size'] = int(contentlength.text)
                        
                        # Ne pas inclure les dossiers ni le dossier racine
                        if file_info['name'] and not file_info.get('type', '').startswith('httpd/unix-directory'):
                            files.append(file_info)
            
        except ET.ParseError as e:
            print(f"Erreur lors du parsing XML: {e}")
        
        return files

def main():
    """Test du connecteur Nextcloud"""
    print("🔗 Test du connecteur Nextcloud")
    print("=" * 50)
    
    # Configuration Nextcloud
    NEXTCLOUD_URL = "https://nextcloud.local"
    USERNAME = "testuser"
    PASSWORD = "UserTest2026"
    
    # Création du connecteur
    nc = NextcloudConnector(NEXTCLOUD_URL, USERNAME, PASSWORD)
    
    # Test de connexion
    print("🔍 Test de connexion...")
    if nc.test_connection():
        print("✅ Connexion réussie !")
    else:
        print("❌ Échec de la connexion")
        return
    
    # Liste des fichiers
    print("\n📋 Liste des fichiers:")
    files = nc.list_files()
    for file_info in files:
        print(f"  📄 {file_info['name']} ({file_info['size']} bytes)")
    
    # Récupération des fichiers texte
    print("\n📚 Récupération des fichiers texte:")
    text_files = nc.get_text_files()
    
    print(f"\n✅ {len(text_files)} fichiers texte récupérés:")
    for filename, content in text_files.items():
        print(f"  📖 {filename}: {len(content)} caractères")
        # Aperçu du contenu
        preview = content[:100].replace('\n', ' ') + "..." if len(content) > 100 else content
        print(f"     Aperçu: {preview}")

if __name__ == "__main__":
    main()