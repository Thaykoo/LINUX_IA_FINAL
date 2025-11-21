#!/usr/bin/env python3
"""
Script de requête RAG sur la collection ChromaDB créée par rag_index_nextcloud.py

Usage:
    python3 rag_query_nextcloud.py "Quelle est la décision principale dans le compte-rendu ?"

Pré-requis:
    - chromadb
    - sentence-transformers (pour embeddings si needed pour re-rank)

"""

import sys
import os
from typing import List

try:
    import chromadb
    from chromadb.config import Settings
except Exception:
    print("[ERROR] chromadb non installé. pip install chromadb")
    sys.exit(1)

CHROMA_DIR = os.path.abspath("./chroma_nextcloud_db")


def query_chroma(question: str, n_results: int = 5):
    client = chromadb.Client(Settings(chroma_db_impl="duckdb+parquet", persist_directory=CHROMA_DIR))
    coll = client.get_collection(name="nextcloud_docs")
    # Query
    results = coll.query(query_texts=[question], n_results=n_results)
    # results contains documents, metadatas, ids, distances
    hits = []
    docs = results.get('documents', [])
    metas = results.get('metadatas', [])
    ids = results.get('ids', [])
    if docs and metas:
        for i, d in enumerate(docs[0]):
            hit = {
                'text': d,
                'metadata': metas[0][i] if metas and metas[0] else {}
            }
            hits.append(hit)
    return hits


def synthesize_answer(question: str, hits: List[dict]) -> str:
    # Simple synth: concatenate top hits with metadata citation
    answer_parts = []
    answer_parts.append(f"Question: {question}\n")
    answer_parts.append("Contexte (extraits pertinents):\n")
    for i, h in enumerate(hits, 1):
        meta = h.get('metadata', {})
        src = meta.get('filename', meta.get('path', 'unknown'))
        text = h.get('text','').strip().replace('\n',' ')
        answer_parts.append(f"[{i}] {text[:400]}... (source: {src})\n")
    # Placeholder LLM: just return combined context and question
    answer = "\n".join(answer_parts)
    answer += "\nRéponse synthétique (reformulation automatique TODO: appeler LLM)\n"
    return answer


if __name__ == '__main__':
    if len(sys.argv) < 2:
        question = input("Question: ")
    else:
        question = " ".join(sys.argv[1:])
    hits = query_chroma(question, n_results=5)
    if not hits:
        print("Aucun résultat trouvé dans la collection. Assurez-vous d'avoir indexé les documents avec rag_index_nextcloud.py")
        sys.exit(1)
    answer = synthesize_answer(question, hits)
    print("\n=== RÉPONSE RAG ===\n")
    print(answer)
