FROM python:3.11-slim

WORKDIR /app

# Installer les dépendances
COPY requirements.txt .
RUN pip install --no-cache-dir fastapi uvicorn httpx chromadb requests

# Copier le serveur MCP simplifié
COPY mcp_server_simple.py mcp_server.py

# Créer le répertoire de données
RUN mkdir -p /app/data

# Exposer le port du serveur MCP
EXPOSE 9000

# Commande de démarrage
CMD ["python", "mcp_server.py"]
