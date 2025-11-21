#!/usr/bin/env python3
"""
Script RAG Avancé - Gestion Complète du Pipeline RAG
Permet le chargement, la recherche et la génération augmentée
"""

import os
import json
from pathlib import Path
from typing import List, Dict

class RAGPipeline:
    def __init__(self, ollama_url="http://localhost:11434", chroma_url="http://localhost:8000"):
        self.ollama_url = ollama_url
        self.chroma_url = chroma_url
        self.collection_name = "llm_tp_collection"
        self.embedding_model = "mistral"
        self.llm_model = "mistral"
        
        try:
            from langchain_community.embeddings import OllamaEmbeddings
            from langchain_community.vectorstores import Chroma
            from langchain_community.llms import Ollama
            from langchain_community.document_loaders import TextLoader, PyPDFLoader
            from langchain.text_splitter import RecursiveCharacterTextSplitter
            
            self.OllamaEmbeddings = OllamaEmbeddings
            self.Chroma = Chroma
            self.Ollama = Ollama
            self.TextLoader = TextLoader
            self.PyPDFLoader = PyPDFLoader
            self.RecursiveCharacterTextSplitter = RecursiveCharacterTextSplitter
        except ImportError:
            raise ImportError("Veuillez installer les dépendances : pip install langchain langchain-community pypdf")
        
        self.embeddings = None
        self.vectorstore = None
        self.llm = None
    
    def initialize(self):
        """Initialiser les composants RAG"""
        print("🔧 Initialisation du pipeline RAG...")
        
        # Embeddings
        self.embeddings = self.OllamaEmbeddings(
            model=self.embedding_model,
            base_url=self.ollama_url
        )
        
        # Vectorstore
        self.vectorstore = self.Chroma(
            collection_name=self.collection_name,
            embedding_function=self.embeddings,
            url=self.chroma_url
        )
        
        # LLM
        self.llm = self.Ollama(
            model=self.llm_model,
            base_url=self.ollama_url,
            temperature=0.7
        )
        
        print("✅ Pipeline RAG initialisé")
    
    def ingest_document(self, document_path: str, chunk_size: int = 500, chunk_overlap: int = 50):
        """Charger et traiter un document (TXT ou PDF)"""
        print(f"\n📄 Chargement du document : {document_path}")
        
        if not Path(document_path).exists():
            raise FileNotFoundError(f"Document non trouvé : {document_path}")
        
        # Charger le document selon son type
        if document_path.lower().endswith('.pdf'):
            loader = self.PyPDFLoader(document_path)
            print("  ℹ️  Type: PDF")
        else:
            loader = self.TextLoader(document_path, encoding="utf-8")
            print("  ℹ️  Type: Texte")
        
        documents = loader.load()
        
        # Chunking
        text_splitter = self.RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len
        )
        texts = text_splitter.split_documents(documents)
        
        # Stocker dans ChromaDB
        self.Chroma.from_documents(
            texts,
            self.embeddings,
            collection_name=self.collection_name,
            url=self.chroma_url,
            persist_directory="/tmp/chroma_data"
        )
        
        print(f"✅ Document ingéré : {len(texts)} chunks créés")
        return len(texts)
    
    def retrieve(self, query: str, k: int = 3) -> List[Dict]:
        """Récupérer les documents pertinents"""
        retriever = self.vectorstore.as_retriever(search_kwargs={"k": k})
        docs = retriever.get_relevant_documents(query)
        
        results = []
        for i, doc in enumerate(docs, 1):
            results.append({
                "id": i,
                "content": doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content,
                "full_content": doc.page_content
            })
        
        return results
    
    def generate(self, query: str, k: int = 3) -> Dict:
        """Pipeline RAG complet : récupération + génération"""
        print(f"\n🔍 Requête : {query}")
        
        # Récupération
        docs = self.vectorstore.as_retriever(search_kwargs={"k": k}).get_relevant_documents(query)
        
        if not docs:
            return {
                "status": "error",
                "message": "Aucun document trouvé"
            }
        
        # Construction du contexte
        context = "\n\n".join([f"Document {i+1}:\n{doc.page_content}" for i, doc in enumerate(docs)])
        
        # Prompt RAG
        prompt = f"""Tu es un assistant IA. Réponds à la question basée sur le contexte fourni.

Contexte:
{context}

Question: {query}

Réponse concise et pertinente:"""
        
        print("⏳ Génération en cours...")
        response = self.llm.invoke(prompt)
        
        return {
            "status": "success",
            "query": query,
            "num_documents_retrieved": len(docs),
            "response": response,
            "sources": [doc.page_content[:100] for doc in docs]
        }
    
    def list_collections(self) -> List[str]:
        """Lister les collections ChromaDB"""
        try:
            import chromadb
            client = chromadb.HttpClient(host="localhost", port=8000)
            collections = [c.name for c in client.list_collections()]
            return collections
        except Exception as e:
            print(f"Erreur : {e}")
            return []
    
    def get_collection_stats(self) -> Dict:
        """Obtenir les stats de la collection"""
        try:
            import chromadb
            client = chromadb.HttpClient(host="localhost", port=8000)
            collection = client.get_collection(name=self.collection_name)
            
            return {
                "collection_name": self.collection_name,
                "num_documents": collection.count(),
                "metadata": collection.metadata
            }
        except Exception as e:
            return {"error": str(e)}


def main():
    """Menu interactif RAG"""
    print("=" * 70)
    print("🚀 PIPELINE RAG AVANCÉ - Plateforme LLM Professionnelle")
    print("=" * 70)
    
    # Initialiser
    try:
        rag = RAGPipeline()
        rag.initialize()
    except Exception as e:
        print(f"❌ Erreur d'initialisation : {e}")
        return
    
    # Menu
    while True:
        print("\n📋 Menu RAG:")
        print("  1. Ingérer un document")
        print("  2. Rechercher des documents")
        print("  3. Pipeline RAG complet (Recherche + Génération)")
        print("  4. Voir les stats ChromaDB")
        print("  5. Lister les collections")
        print("  6. Quitter")
        
        choice = input("\nChoisissez une option (1-6) : ").strip()
        
        if choice == "1":
            doc_path = input("Chemin du document : ").strip()
            try:
                chunks = rag.ingest_document(doc_path)
                print(f"✅ Document ingéré avec succès ({chunks} chunks)")
            except Exception as e:
                print(f"❌ Erreur : {e}")
        
        elif choice == "2":
            query = input("Votre requête : ").strip()
            try:
                results = rag.retrieve(query)
                print(f"\n📄 {len(results)} document(s) trouvé(s) :")
                for r in results:
                    print(f"  {r['id']}. {r['content']}")
            except Exception as e:
                print(f"❌ Erreur : {e}")
        
        elif choice == "3":
            query = input("Votre requête : ").strip()
            try:
                result = rag.generate(query)
                if result["status"] == "success":
                    print(f"\n✅ Réponse générée ({result['num_documents_retrieved']} docs utilisés) :")
                    print(f"\n{result['response']}")
                else:
                    print(f"❌ {result['message']}")
            except Exception as e:
                print(f"❌ Erreur : {e}")
        
        elif choice == "4":
            try:
                stats = rag.get_collection_stats()
                print(f"\n📊 Stats ChromaDB :")
                for key, value in stats.items():
                    print(f"  {key}: {value}")
            except Exception as e:
                print(f"❌ Erreur : {e}")
        
        elif choice == "5":
            try:
                collections = rag.list_collections()
                if collections:
                    print(f"\n📦 Collections trouvées :")
                    for col in collections:
                        print(f"  - {col}")
                else:
                    print("Aucune collection trouvée")
            except Exception as e:
                print(f"❌ Erreur : {e}")
        
        elif choice == "6":
            print("\n👋 À bientôt!")
            break
        
        else:
            print("❌ Option invalide")


if __name__ == "__main__":
    main()
