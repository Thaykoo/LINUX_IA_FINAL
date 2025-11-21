#!/usr/bin/env python3
"""
Serveur MCP minimal (Flask) exposant outils Nextcloud + RAG
Endpoints:
 - POST /tools/list_files  -> {"path":"/IA-RAG/Docs-Nextcloud"}
 - POST /tools/read_file   -> {"path":"/IA-RAG/Docs-Nextcloud/file.docx"}
 - POST /tools/write_file  -> {"path":"/IA-RAG/Docs-Nextcloud/syntheses/out.txt","content":"..."}
 - POST /tools/rag_search  -> {"query":"...","n_results":3}

Démarrage:
    python3 app.py
"""

from flask import Flask, request, jsonify
from nextcloud_connector import NextcloudConnector
import os

app = Flask(__name__)

# Config
NEXTCLOUD_URL = os.environ.get('NEXTCLOUD_URL','https://nextcloud.local')
NEXTCLOUD_USER = os.environ.get('NEXTCLOUD_USER','testuser')
NEXTCLOUD_PASSWORD = os.environ.get('NEXTCLOUD_PASSWORD','UserTest2026')

# Chromadb settings
try:
    import chromadb
    from chromadb.config import Settings
    CHROMA_DIR = os.path.abspath('./chroma_nextcloud_db')
    chroma_client = chromadb.Client(Settings(chroma_db_impl='duckdb+parquet', persist_directory=CHROMA_DIR))
    collection = None
    try:
        collection = chroma_client.get_collection(name='nextcloud_docs')
    except Exception:
        collection = None
except Exception:
    chroma_client = None
    collection = None

nc = NextcloudConnector(NEXTCLOUD_URL, NEXTCLOUD_USER, NEXTCLOUD_PASSWORD)

@app.route('/tools/list_files', methods=['POST'])
def list_files():
    data = request.get_json() or {}
    path = data.get('path','/IA-RAG/Docs-Nextcloud')
    files = nc.list_files(path=path)
    return jsonify({'ok': True, 'files': files})

@app.route('/tools/read_file', methods=['POST'])
def read_file():
    data = request.get_json() or {}
    path = data.get('path')
    if not path:
        return jsonify({'ok': False, 'error': 'path required'}), 400
    content = nc.download_file(path)
    if content is None:
        return jsonify({'ok': False, 'error': 'download failed'}), 500
    # try to extract text
    text = nc._extract_text_content(os.path.basename(path), content)
    return jsonify({'ok': True, 'content': text})

@app.route('/tools/write_file', methods=['POST'])
def write_file():
    data = request.get_json() or {}
    path = data.get('path')
    content = data.get('content','')
    if not path:
        return jsonify({'ok': False, 'error': 'path required'}), 400
    url = f"{NEXTCLOUD_URL}/remote.php/dav/files/{NEXTCLOUD_USER}{path}"
    import requests
    try:
        r = requests.put(url, auth=(NEXTCLOUD_USER, NEXTCLOUD_PASSWORD), data=content, verify=False)
        if r.status_code in (200,201,204):
            return jsonify({'ok': True})
        else:
            return jsonify({'ok': False, 'status': r.status_code, 'text': r.text}), 500
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)}), 500

@app.route('/tools/rag_search', methods=['POST'])
def rag_search():
    data = request.get_json() or {}
    query = data.get('query','')
    n_results = int(data.get('n_results',3))
    if not collection:
        return jsonify({'ok': False, 'error': 'Chroma collection not available'})
    res = collection.query(query_texts=[query], n_results=n_results)
    return jsonify({'ok': True, 'results': res})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=9001)
