#!/usr/bin/env python3
"""
Indexe les documents stockés dans Nextcloud (IA-RAG/Docs-Nextcloud) dans ChromaDB.
Utilise NextcloudConnector (déjà présent dans tp_integration) pour l'accès WebDAV.
Génère des embeddings via sentence-transformers et stocke dans ChromaDB (duckdb+parquet persistent).

Usage:
    python3 rag_index_nextcloud.py --path "/IA-RAG/Docs-Nextcloud"

Pré-requis (venv):
    pip install -r requirements_tp3.txt

"""

import argparse
import os
from pathlib import Path
from nextcloud_connector import NextcloudConnector

# Embeddings & vector DB
try:
    from sentence_transformers import SentenceTransformer
    import chromadb
    from chromadb.config import Settings
except Exception:
    print("[WARN] Certaines dépendances (sentence-transformers, chromadb) ne sont pas installées.")
    print("Installez-les dans le venv: pip install sentence-transformers chromadb")

# Utilitaires
import math
import time

CHROMA_DIR = os.path.abspath("./chroma_nextcloud_db")
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
CHUNK_SIZE = 500
OVERLAP = 50


def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=OVERLAP):
    chunks = []
    start = 0
    length = len(text)
    while start < length:
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start = end - overlap
        if start < 0:
            start = 0
    return chunks


def get_files_recursive(nc: NextcloudConnector, base_path: str):
    """Liste récursive des fichiers à partir d'un dossier Nextcloud (chemin commençant par /)"""
    result = []
    stack = [base_path]
    while stack:
        cur = stack.pop()
        files = nc.list_files(path=cur)
        for f in files:
            # f has keys 'path','name','type'
            # détecter dossier via type
            is_dir = False
            ctype = f.get('type','')
            if ctype and 'directory' in ctype.lower():
                is_dir = True
            # if name ends with / consider folder
            if is_dir:
                stack.append(f.get('path'))
            else:
                result.append(f)
    return result


def index_nextcloud(path: str, nc_url: str, username: str, password: str):
    print(f"📥 Connexion Nextcloud {nc_url} as {username}")
    nc = NextcloudConnector(nc_url, username, password)
    ok = nc.test_connection()
    if not ok:
        print("❌ Impossible de se connecter à Nextcloud. Vérifiez URL/credentials.")
        return

    print(f"📂 Recherche des fichiers sous: {path}")
    files = get_files_recursive(nc, path)
    print(f"🔎 {len(files)} fichiers trouvés")

    # Charger modèle d'embedding
    print(f"🧠 Chargement du modèle d'embeddings: {EMBED_MODEL_NAME}")
    model = SentenceTransformer(EMBED_MODEL_NAME)

    # Initialiser Chroma client
    client = chromadb.Client(Settings(chroma_db_impl="duckdb+parquet", persist_directory=CHROMA_DIR))
    # delete existing collection if present
    coll_name = "nextcloud_docs"
    try:
        client.delete_collection(name=coll_name)
    except Exception:
        pass
    collection = client.create_collection(name=coll_name)

    total_chunks = 0
    for f in files:
        fname = f.get('name')
        fpath = f.get('path')
        print(f"\n📄 Traitement: {fname} ({fpath})")
        content_bytes = nc.download_file(fpath)
        if not content_bytes:
            print(" ⚠️  impossible de télécharger")
            continue
        text = nc._extract_text_content(fname, content_bytes)
        if not text or len(text.strip()) < 30:
            print(" ⚠️  pas assez de texte extrait, ignoré")
            continue
        chunks = chunk_text(text)
        embeddings = model.encode(chunks, show_progress_bar=False)
        ids = [f"{fname.replace(' ','_')}_chunk_{i}" for i in range(len(chunks))]
        metadatas = [{
            'filename': fname,
            'path': fpath,
            'chunk_index': i,
            'timestamp': int(time.time())
        } for i in range(len(chunks))]

        # add to collection in batches
        batch = 100
        for i in range(0, len(chunks), batch):
            b_docs = chunks[i:i+batch]
            b_emb = embeddings[i:i+batch]
            b_ids = ids[i:i+batch]
            b_meta = metadatas[i:i+batch]
            collection.add(documents=b_docs, metadatas=b_meta, ids=b_ids, embeddings=b_emb)
            total_chunks += len(b_docs)
            print(f"  ➕ ajouté {len(b_docs)} chunks")

    # persist
    client.persist()
    print(f"\n✅ Indexation terminée: {total_chunks} chunks indexés dans ChromaDB ({CHROMA_DIR})")


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--path', default='/IA-RAG/Docs-Nextcloud', help='Chemin Nextcloud à indexer (chemin DAV / startswith /)')
    parser.add_argument('--url', default='https://nextcloud.local', help='Base URL Nextcloud')
    parser.add_argument('--user', default='testuser')
    parser.add_argument('--password', default='UserTest2026')
    args = parser.parse_args()

    index_nextcloud(args.path, args.url, args.user, args.password)
