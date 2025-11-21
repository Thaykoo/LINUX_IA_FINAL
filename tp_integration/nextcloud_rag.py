#!/usr/bin/env python3
"""
RAG intégré avec Nextcloud
Ce script combine le RAG du TP1 avec les documents de Nextcloud du TP2
"""

import os
import sys
import json
from pathlib import Path
from typing import List, Dict, Optional
import chromadb
from chromadb.config import Settings
import openai
from datetime import datetime

# Import du connecteur Nextcloud
from nextcloud_connector import NextcloudConnector

class NextcloudRAG:
    """RAG qui utilise les documents de Nextcloud comme source"""
    
    def __init__(self, nextcloud_url: str, username: str, password: str, 
                 openai_api_key: str, model: str = "gpt-3.5-turbo"):
        """
        Initialise le RAG avec Nextcloud
        
        Args:
            nextcloud_url: URL de Nextcloud
            username: Utilisateur Nextcloud  
            password: Mot de passe Nextcloud
            openai_api_key: Clé API OpenAI/LiteLLM
            model: Modèle à utiliser
        """
        self.nc_connector = NextcloudConnector(nextcloud_url, username, password)
        self.openai_client = openai.OpenAI(api_key=openai_api_key)
        self.model = model
        
        # Configuration ChromaDB
        self.chroma_client = chromadb.PersistentClient(
            path="./chroma_nextcloud_db",
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Collection pour les documents Nextcloud
        self.collection = self.chroma_client.get_or_create_collection(
            name="nextcloud_documents",
            metadata={"description": "Documents récupérés depuis Nextcloud"}
        )
        
        print("🔗 RAG Nextcloud initialisé")
    
    def sync_documents(self) -> bool:
        """
        Synchronise les documents depuis Nextcloud vers ChromaDB
        
        Returns:
            True si la synchronisation réussit
        """
        print("🔄 Synchronisation avec Nextcloud...")
        
        # Test de connexion
        if not self.nc_connector.test_connection():
            print("❌ Impossible de se connecter à Nextcloud")
            return False
        
        # Récupération des fichiers texte
        text_files = self.nc_connector.get_text_files()
        
        if not text_files:
            print("⚠️  Aucun fichier texte trouvé dans Nextcloud")
            return False
        
        # Nettoyage de la collection existante
        try:
            self.chroma_client.delete_collection("nextcloud_documents")
            self.collection = self.chroma_client.create_collection("nextcloud_documents")
            print("🧹 Collection nettoyée")
        except:
            pass
        
        # Ajout des documents à ChromaDB
        documents = []
        metadatas = []
        ids = []
        
        for i, (filename, content) in enumerate(text_files.items()):
            # Découpage en chunks si le document est trop long
            chunks = self._split_text(content, max_length=1000)
            
            for j, chunk in enumerate(chunks):
                documents.append(chunk)
                metadatas.append({
                    "filename": filename,
                    "chunk_id": j,
                    "total_chunks": len(chunks),
                    "sync_time": datetime.now().isoformat()
                })
                ids.append(f"{filename}_chunk_{j}")
        
        # Insertion dans ChromaDB
        if documents:
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            print(f"✅ {len(documents)} chunks ajoutés depuis {len(text_files)} fichiers")
            return True
        
        return False
    
    def query(self, question: str, n_results: int = 3) -> str:
        """
        Pose une question au RAG avec les documents Nextcloud
        
        Args:
            question: Question à poser
            n_results: Nombre de résultats à récupérer
            
        Returns:
            Réponse générée par le LLM
        """
        print(f"❓ Question: {question}")
        
        # Recherche dans ChromaDB
        results = self.collection.query(
            query_texts=[question],
            n_results=n_results
        )
        
        if not results['documents'] or not results['documents'][0]:
            return "❌ Aucun document pertinent trouvé dans Nextcloud."
        
        # Construction du contexte
        context_parts = []
        for i, doc in enumerate(results['documents'][0]):
            metadata = results['metadatas'][0][i]
            filename = metadata.get('filename', 'Document inconnu')
            context_parts.append(f"[{filename}]: {doc}")
        
        context = "\n\n".join(context_parts)
        
        # Construction du prompt
        prompt = f"""
Contexte provenant des documents Nextcloud:
{context}

Question: {question}

Instructions: Réponds à la question en te basant sur les documents fournis depuis Nextcloud. 
Si l'information n'est pas disponible dans les documents, indique-le clairement.
Cite les noms des fichiers quand tu utilises leurs informations.
"""
        
        # Appel au LLM
        try:
            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Tu es un assistant qui répond aux questions en se basant sur des documents stockés dans Nextcloud."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            answer = response.choices[0].message.content
            print(f"✅ Réponse générée ({len(answer)} caractères)")
            return answer
            
        except Exception as e:
            error_msg = f"❌ Erreur lors de la génération de la réponse: {e}"
            print(error_msg)
            return error_msg
    
    def get_collection_info(self) -> Dict:
        """Retourne des informations sur la collection"""
        try:
            count = self.collection.count()
            return {
                "document_count": count,
                "collection_name": "nextcloud_documents"
            }
        except Exception as e:
            return {"error": str(e)}
    
    def _split_text(self, text: str, max_length: int = 1000) -> List[str]:
        """Découpe un texte en chunks"""
        if len(text) <= max_length:
            return [text]
        
        chunks = []
        words = text.split()
        current_chunk = []
        current_length = 0
        
        for word in words:
            if current_length + len(word) + 1 > max_length:
                if current_chunk:
                    chunks.append(" ".join(current_chunk))
                    current_chunk = [word]
                    current_length = len(word)
                else:
                    chunks.append(word[:max_length])
            else:
                current_chunk.append(word)
                current_length += len(word) + 1
        
        if current_chunk:
            chunks.append(" ".join(current_chunk))
        
        return chunks

def main():
    """Test du RAG intégré avec Nextcloud"""
    print("🚀 RAG intégré Nextcloud + LLM")
    print("=" * 50)
    
    # Configuration
    NEXTCLOUD_URL = "https://nextcloud.local"
    USERNAME = "testuser"
    PASSWORD = "UserTest2026"
    OPENAI_API_KEY = "fake-key-for-litellm"  # Clé pour LiteLLM
    MODEL = "gpt-3.5-turbo"
    
    # Initialisation du RAG
    rag = NextcloudRAG(NEXTCLOUD_URL, USERNAME, PASSWORD, OPENAI_API_KEY, MODEL)
    
    # Synchronisation avec Nextcloud
    print("\n🔄 Synchronisation avec Nextcloud...")
    if not rag.sync_documents():
        print("❌ Échec de la synchronisation")
        return
    
    # Informations sur la collection
    info = rag.get_collection_info()
    print(f"📊 Collection: {info.get('document_count', 0)} documents indexés")
    
    # Questions de test
    test_questions = [
        "Que contiennent les documents de Nextcloud ?",
        "Résume les informations principales des fichiers",
        "Quels sont les sujets abordés dans les documents ?"
    ]
    
    print("\n❓ Questions de test:")
    for i, question in enumerate(test_questions, 1):
        print(f"\n--- Question {i} ---")
        answer = rag.query(question)
        print(f"Réponse: {answer}")
        print("-" * 50)

if __name__ == "__main__":
    main()