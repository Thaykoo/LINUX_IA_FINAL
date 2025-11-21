#!/usr/bin/env python3
"""
Script de test pour vérifier le support des fichiers .docx
"""

from docx import Document
from io import BytesIO
import sys
import os

def create_test_docx():
    """Crée un fichier .docx de test"""
    print("📝 Création d'un fichier Word de test...")
    
    # Créer un nouveau document Word
    doc = Document()
    
    # Ajouter du contenu
    doc.add_heading('Document de test Nextcloud', 0)
    
    paragraph = doc.add_paragraph('Ceci est un fichier Word de test pour vérifier le support des fichiers .docx dans le connecteur Nextcloud.')
    
    doc.add_heading('Section 1: Introduction', level=1)
    doc.add_paragraph('Ce document contient plusieurs paragraphes pour tester l\'extraction de texte.')
    
    doc.add_heading('Section 2: Fonctionnalités', level=1)
    doc.add_paragraph('Le connecteur Nextcloud peut maintenant:')
    
    # Ajouter une liste
    doc.add_paragraph('• Lire les fichiers .txt et .md', style='List Bullet')
    doc.add_paragraph('• Extraire le texte des fichiers .docx', style='List Bullet')
    doc.add_paragraph('• Traiter les fichiers PDF (basique)', style='List Bullet')
    
    doc.add_heading('Section 3: Conclusion', level=1)
    doc.add_paragraph('L\'intégration avec Nextcloud permet d\'utiliser tous ces types de documents dans le système RAG.')
    
    # Sauvegarder dans un BytesIO pour simuler un téléchargement
    docx_bytes = BytesIO()
    doc.save(docx_bytes)
    docx_bytes.seek(0)
    
    return docx_bytes.getvalue()

def test_docx_extraction():
    """Test l'extraction de texte d'un fichier .docx"""
    from nextcloud_connector import NextcloudConnector
    
    print("🧪 Test d'extraction de texte .docx...")
    
    # Créer un connecteur factice
    nc = NextcloudConnector("https://test.local", "test", "test")
    
    # Créer un fichier .docx de test
    docx_content = create_test_docx()
    
    # Tester l'extraction
    extracted_text = nc._extract_text_content("test_document.docx", docx_content)
    
    if extracted_text:
        print("✅ Extraction réussie !")
        print(f"📄 Texte extrait ({len(extracted_text)} caractères):")
        print("-" * 50)
        print(extracted_text)
        print("-" * 50)
        return True
    else:
        print("❌ Échec de l'extraction")
        return False

def main():
    """Test principal"""
    print("🔬 Test du support des fichiers .docx")
    print("=" * 50)
    
    try:
        success = test_docx_extraction()
        if success:
            print("\n✅ Le support des fichiers .docx fonctionne parfaitement !")
        else:
            print("\n❌ Problème avec le support des fichiers .docx")
    except Exception as e:
        print(f"\n❌ Erreur lors du test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()