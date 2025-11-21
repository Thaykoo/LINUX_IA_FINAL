TP3 - RAG sur Nextcloud & Agents MCP
====================================

Objectif rapide
----------------
Scripts fournis pour indexer les documents Nextcloud et interroger la base vectorielle (ChromaDB). Un serveur MCP minimal est inclus pour exposer tools.

Fichiers clés
-------------
- `rag_index_nextcloud.py` : indexe les fichiers du dossier Nextcloud spécifié dans ChromaDB (duckdb+parquet persist).
- `rag_query_nextcloud.py` : interroge la collection indexée et retourne les extraits pertinents.
- `requirements_tp3.txt` : dépendances Python recommandées.
- `mcp_server/` : serveur MCP existant (FastAPI) dans `mcp_server.py` (déjà présent). Vous pouvez l'utiliser pour exposer tools.

Installation rapide
-------------------
(à lancer depuis `tp_integration`)

1) Créer et activer un venv

```bash
python3 -m venv venv_tp3
source venv_tp3/bin/activate
pip install --upgrade pip
pip install -r requirements_tp3.txt
```

2) Indexer les documents Nextcloud

```bash
# Indexe le dossier /IA-RAG/Docs-Nextcloud
python3 rag_index_nextcloud.py --path "/IA-RAG/Docs-Nextcloud" --url "https://nextcloud.local" --user testuser --password UserTest2026
```

3) Interroger (exemple)

```bash
python3 rag_query_nextcloud.py "Quelles sont les décisions de sécurité dans les comptes-rendus ?"
```

4) Lancer le serveur MCP (optionnel)

```bash
# depuis le répertoire racine mcp_server
cd ../mcp_server
# utiliser le Dockerfile existant ou exécuter directement (requires chromadb etc.)
python3 mcp_server.py
```

Notes / Dépannage
-----------------
- Si ChromaDB crash ou indique des erreurs de schéma, regardez la version de `chromadb` installée ; la compatibilité varie. L'approche duckdb+parquet est la plus portable pour stockage local.
- Si `sentence-transformers` manque, installez-le via pip.
- Pour la lecture des PDF, PyPDF2 est utilisé mais l'extraction peut être imparfaite ; pour docs complexes, utilisez `pdfminer.six`.

Prochaines étapes recommandées
------------------------------
- Ajouter un script pour créer automatiquement les dossiers `IA-RAG/Docs-Nextcloud` et y uploader 3 documents d'exemple.
- Intégrer le LLM (LiteLLM/OpenWebUI) pour formater la réponse finale (rag_query_nextcloud appelle aujourd'hui une synthèse basique).