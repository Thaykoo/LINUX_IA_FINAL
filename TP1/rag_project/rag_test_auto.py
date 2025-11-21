#!/usr/bin/env python3
"""
Script RAG Automatisé - Test du Pipeline RAG Complet
Exécute automatiquement : Ingestion + Recherche + Génération
"""

import os
import sys
from pathlib import Path

# Configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
CHROMA_URL = os.getenv("CHROMA_URL", "http://localhost:8000")
DOCUMENT_PATH = "./document_source.txt"
COLLECTION_NAME = "llm_tp_collection"

print("=" * 70)
print("🚀 PIPELINE RAG AVANCÉ - Test Automatisé")
print("=" * 70)
print(f"\nConfiguration:")
print(f"  - Ollama: {OLLAMA_BASE_URL}")
print(f"  - ChromaDB: {CHROMA_URL}")
print(f"  - Document: {DOCUMENT_PATH}")
print(f"  - Collection: {COLLECTION_NAME}")

try:
    from langchain_community.embeddings import OllamaEmbeddings
    from langchain_community.vectorstores import Chroma
    from langchain_community.llms import Ollama
    from langchain_community.document_loaders import TextLoader, PyPDFLoader
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    
    print("\n✅ Dépendances chargées")
except ImportError as e:
    print(f"\n❌ Erreur : {e}")
    print("Installez les dépendances : pip install langchain langchain-community pypdf")
    sys.exit(1)

try:
    # 1. Initialisation
    print("\n[1/4] Initialisation du pipeline RAG...")
    embeddings = OllamaEmbeddings(
        model="mistral",
        base_url=OLLAMA_BASE_URL
    )
    print("  ✓ Embeddings Ollama initialisés")
    
    llm = Ollama(
        model="mistral",
        base_url=OLLAMA_BASE_URL,
        temperature=0.7
    )
    print("  ✓ LLM Ollama initialisé")
    
    # 2. Ingestion du document
    print("\n[2/4] Ingestion du document...")
    if not Path(DOCUMENT_PATH).exists():
        print(f"  ✗ Document non trouvé : {DOCUMENT_PATH}")
        sys.exit(1)
    
    # Détection du type de fichier et chargement approprié
    if DOCUMENT_PATH.lower().endswith('.pdf'):
        loader = PyPDFLoader(DOCUMENT_PATH)
        print("  ℹ️  Type de document: PDF")
    else:
        loader = TextLoader(DOCUMENT_PATH, encoding="utf-8")
        print("  ℹ️  Type de document: Texte")
    
    documents = loader.load()
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        length_function=len
    )
    texts = text_splitter.split_documents(documents)
    print(f"  ✓ Document chargé et divisé en {len(texts)} chunks")
    
    # Stockage dans ChromaDB
    vectorstore = Chroma.from_documents(
        texts,
        embeddings,
        collection_name=COLLECTION_NAME,
        persist_directory="/tmp/chroma_data"
    )
    print("  ✓ Documents stockés dans ChromaDB")
    
    # 3. Recherche
    print("\n[3/4] Test de recherche et récupération...")
    query = "Qu'est-ce que la plateforme LLM professionnelle et ses capacités?"
    print(f"  Requête: '{query}'")
    
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
    docs = retriever.get_relevant_documents(query)
    print(f"  ✓ {len(docs)} document(s) trouvé(s)")
    
    for i, doc in enumerate(docs, 1):
        content = doc.page_content[:80] + "..." if len(doc.page_content) > 80 else doc.page_content
        print(f"    Document {i}: {content}")
    
    # 4. Génération avec contexte
    print("\n[4/4] Génération augmentée par le contexte...")
    context = "\n\n".join([f"Document {i+1}:\n{doc.page_content}" for i, doc in enumerate(docs)])
    
    prompt = f"""Tu es un assistant IA expert. Réponds à la question basée sur le contexte fourni.

Contexte:
{context}

Question: {query}

Réponse concise et pertinente:"""
    
    print("  ⏳ Génération en cours...")
    response = llm.invoke(prompt)
    
    print(f"\n  ✅ Réponse générée par le LLM :")
    print(f"\n{response}")
    
    # Résumé final
    print("\n" + "=" * 70)
    print("✅ Pipeline RAG Terminé avec Succès!")
    print("=" * 70)
    print(f"\nRésumé:")
    print(f"  📦 Chunks traitées: {len(texts)}")
    print(f"  🔍 Documents récupérés: {len(docs)}")
    print(f"  🤖 Modèle LLM: mistral")
    print(f"  💾 Collection ChromaDB: {COLLECTION_NAME}")
    print("=" * 70)

except Exception as e:
    print(f"\n❌ Erreur : {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
