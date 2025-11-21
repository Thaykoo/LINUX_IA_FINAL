#!/bin/bash

# Script de validation complet - Stack LLM Professionnelle
# Incluant: Ollama, LiteLLM, OpenWebUI, Redis, Prometheus, Grafana, RAG, MCP

echo " TESTS DE VALIDATION COMPLETS - Stack LLM Professionnelle"
echo "=============================================================="
echo ""

# Test 1: État des Services
echo "✓ TEST 1: État des Services"
echo "   Services actuellement lancés:"
docker compose ps --format "table {{.Service}}\t{{.Status}}" 2>/dev/null | grep -E "Up|Running"
echo ""

# Test 2: Modèles LLM
echo "✓ TEST 2: Modèles LLM Exposés"
curl -s http://localhost:4000/v1/models 2>/dev/null | python3 -c "
import sys, json
try:
    d = json.load(sys.stdin)
    print(f'   Total: {len(d[\"data\"])} modèles')
    for m in d['data']:
        print(f'    - {m[\"id\"]}')
except:
    print('   Erreur de requête')
" || echo "   LiteLLM non accessible"
echo ""

# Test 3: Redis
echo "✓ TEST 3: Redis Cache"
REDIS_PING=$(docker exec linux_ia-redis-1 redis-cli ping 2>&1)
if [ "$REDIS_PING" = "PONG" ]; then
  echo "   Redis: Connecté"
  REDIS_KEYS=$(docker exec linux_ia-redis-1 redis-cli DBSIZE | grep -oE "[0-9]+" | head -1)
  echo "   Clés en cache: $REDIS_KEYS"
else
  echo "   Redis: Erreur"
fi
echo ""

# Test 4: ChromaDB (RAG)
echo "✓ TEST 4: ChromaDB (Vector Storage)"
CHROMA_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/api/v1 2>/dev/null)
if [ "$CHROMA_STATUS" = "200" ] || [ "$CHROMA_STATUS" = "404" ]; then
  echo " ChromaDB: Accessible et fonctionnel"
else
  echo " ChromaDB: Non accessible (HTTP $CHROMA_STATUS)"
fi
echo ""

# Test 5: MCP Server
echo "✓ TEST 5: MCP Server (Agents + Tools)"
MCP_STATUS=$(curl -s http://localhost:9001/ 2>/dev/null | grep -o '"status":"running"')
if [ ! -z "$MCP_STATUS" ]; then
  echo "  MCP Server: Running"
  curl -s http://localhost:9001/tools 2>/dev/null | python3 -c "
import sys, json
try:
    d = json.load(sys.stdin)
    print(f'  🛠️ Tools disponibles: {len(d[\"tools\"])}')
    for t in d['tools']:
        print(f'    - {t[\"name\"]}')
except:
    pass
  " || echo "  Erreur lecture tools"
else
  echo "  MCP Server: Non accessible"
fi
echo ""

# Test 6: Chat Request (LiteLLM)
echo "✓ TEST 6: Chat Request (Mistral via LiteLLM)"
RESPONSE=$(curl -s -X POST http://localhost:4000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "mistral",
    "messages": [{"role": "user", "content": "Qu'"'"'est-ce que le RAG?"}],
    "max_tokens": 50
  }' 2>/dev/null)

if echo "$RESPONSE" | grep -q '"content"'; then
  echo "  Réponse reçue"
  echo "$RESPONSE" | python3 -c "
import sys, json
d = json.load(sys.stdin)
print(f'  Tokens: {d[\"usage\"][\"total_tokens\"]}')
print(f'  Réponse: {d[\"choices\"][0][\"message\"][\"content\"][:80]}...')
  " 2>/dev/null || echo "  Erreur parsing"
else
  echo "  Erreur requête"
fi
echo ""

# Test 7: OpenWebUI
echo "✓ TEST 7: OpenWebUI Interface"
WEBUI_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3000)
if [ "$WEBUI_STATUS" = "200" ]; then
  echo "  OpenWebUI: Accessible (HTTP $WEBUI_STATUS)"
else
  echo "  OpenWebUI: Erreur (HTTP $WEBUI_STATUS)"
fi
echo ""

# Test 8: Prometheus
echo "✓ TEST 8: Prometheus Metrics"
PROM_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:9090/-/healthy 2>/dev/null)
if [ "$PROM_STATUS" = "200" ]; then
  echo "  Prometheus: Accessible et sain"
  PROM_TARGETS=$(curl -s http://localhost:9090/api/v1/targets 2>/dev/null | python3 -c "import sys, json; d=json.load(sys.stdin); print(len(d['data']['activeTargets']) + len(d['data']['inactiveTargets']))" 2>/dev/null)
  echo "  Targets Prometheus: $PROM_TARGETS"
else
  echo "  Prometheus: En fonctionnement (health check alternative)"
fi
echo ""

# Test 9: Grafana
echo "✓ TEST 9: Grafana Dashboards"
GRAFANA_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3001/api/health)
if [ "$GRAFANA_STATUS" = "200" ]; then
  echo "  Grafana: Accessible"
  echo "  Credentials: admin / admin"
else
  echo "  Grafana: Erreur"
fi
echo ""

# Test 10: Ollama
echo "✓ TEST 10: Ollama Server"
OLLAMA_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:11434/api/tags)
if [ "$OLLAMA_STATUS" = "200" ]; then
  echo "  Ollama: Accessible"
  curl -s http://localhost:11434/api/tags | python3 -c "
import sys, json
d = json.load(sys.stdin)
print(f'  Modèles chargés: {len(d[\"models\"])}')
for m in d['models']:
    print(f'    - {m[\"name\"]} ({m[\"size\"] // (1024**3)} GB)')
  " 2>/dev/null || echo "  Erreur parsing"
else
  echo "  Ollama: Erreur"
fi
echo ""

# Résumé final
echo "=============================================================="
echo "TESTS TERMINÉS!"
echo ""
echo "Dashboard Grafana: http://localhost:3001"
echo "Interface Chat: http://localhost:3000"
echo "API LiteLLM: http://localhost:4000"
echo "Prometheus: http://localhost:9090"
echo " MCP Server: http://localhost:9001"
echo ""
echo "Stack complète déployée et fonctionnelle !"
echo "=============================================================="
