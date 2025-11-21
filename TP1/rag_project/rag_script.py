#!/usr/bin/env python3
"""Script RAG Simple - Traitement des Documents avec ChromaDB"""

import os
import sys
import requests

# Configuration
OLLAMA_BASE_URL = "http://localhost:11434"
EMBEDDING_MODEL = "mistral"
DOCUMENT_PATH = "./document_source.txt"
CHROMA_COLLECTION_NAME = "llm_tp_collection"

print("=" * 60)
print("🚀 RAG Pipeline - ChromaDB Integration")
print("=" * 60)

# Étape 1 : Charger et diviser le document
print("\n[1/4] Chargement et chunking du document...")
try:
    with open(DOCUMENT_PATH, 'r', encoding='utf-8') as f:
        document_text = f.read()
    
    chunk_size = 500
    chunk_overlap = 50
    chunks = []
    
    for i in range(0, len(document_text), chunk_size - chunk_overlap):
        chunk = document_text[i:i + chunk_size]
        if chunk.strip():
            chunks.append(chunk)
    
    print(f"  ✓ Document chargé: {len(document_text)} caractères")
    print(f"  ✓ Divisé en {len(chunks)} chunks")
    
except FileNotFoundError:
    print(f"  ✗ Le fichier {DOCUMENT_PATH} n'existe pas!")
    sys.exit(1)

# Étape 2 : Connexion à ChromaDB via Client Ephemeral
print("\n[2/4] Connexion à ChromaDB (Ephemeral)...")
try:
    import chromadb
    
    # Client Ephemeral (en mémoire avec persistance local)
    client = chromadb.EphemeralClient()
    print(f"  ✓ Client ChromaDB initialisé")
    
except Exception as e:
    print(f"  ✗ Erreur: {e}")
    sys.exit(1)

# Étape 3 : Génération des embeddings et stockage
print("\n[3/4] Génération des embeddings et stockage...")
try:
    # Vérifier qu'Ollama est accessible
    ollama_response = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
    if ollama_response.status_code != 200:
        print(f"  ✗ Ollama n'est pas accessible")
        sys.exit(1)
    
    # Créer la collection
    collection = client.get_or_create_collection(
        name=CHROMA_COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )
    print(f"  ✓ Collection créée: {CHROMA_COLLECTION_NAME}")
    
    # Ajouter les chunks
    for i, chunk in enumerate(chunks):
        try:
            # Générer l'embedding
            response = requests.post(
                f"{OLLAMA_BASE_URL}/api/embeddings",
                json={"model": EMBEDDING_MODEL, "prompt": chunk},
                timeout=30
            )
            
            if response.status_code != 200:
                continue
            
            embedding = response.json().get("embedding")
            
            # Ajouter à ChromaDB
            collection.add(
                ids=[f"chunk_{i}"],
                embeddings=[embedding],
                metadatas=[{"chunk_index": i}],
                documents=[chunk]
            )
            
            if (i + 1) % 5 == 0 or i == len(chunks) - 1:
                print(f"  ✓ {i + 1}/{len(chunks)} chunks traités")
        
        except Exception as e:
            print(f"  ⚠ Erreur chunk {i}: {e}")
            continue
    
    print(f"  ✓ Tous les embeddings stockés")
    
except Exception as e:
    print(f"  ✗ Erreur: {e}")
    sys.exit(1)

# Étape 4 : Test de récupération
print("\n[4/4] Test de récupération...")
try:
    test_query = "Qu'est-ce que la plateforme LLM professionnelle?"
    
    # Générer l'embedding de la requête
    response = requests.post(
        f"{OLLAMA_BASE_URL}/api/embeddings",
        json={"model": EMBEDDING_MODEL, "prompt": test_query},
        timeout=30
    )
    
    if response.status_code == 200:
        query_embedding = response.json().get("embedding")
        
        # Chercher les documents similaires
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=3
        )
        
        print(f"  ✓ Query: '{test_query}'")
        print(f"  ✓ Documents trouvés: {len(results['documents'][0])}")
        
        for i, (doc, distance) in enumerate(zip(results['documents'][0], results['distances'][0])):
            print(f"\n  Document {i+1}:")
            print(f"    Distance: {distance:.4f}")
            print(f"    Contenu: {doc[:80]}...")

except Exception as e:
    print(f"  ⚠ Erreur test: {e}")

# Résumé
print("\n" + "=" * 60)
print("✅ Processus RAG Terminé!")
print("=" * 60)
print(f"\nRésumé:")
print(f"  📄 Document: {len(document_text)} caractères")
print(f"  📦 Chunks: {len(chunks)}")
print(f"  �� Modèle: {EMBEDDING_MODEL}")
print(f"  📚 Collection: {CHROMA_COLLECTION_NAME}")
print("=" * 60)
