#!/bin/bash

# Script de validation - Load-Balancing & Cache Redis
# Usage: bash test-litellm.sh

echo "TESTS DE VALIDATION - LiteLLM Load-Balancing & Cache"
echo "========================================================="
echo ""

# Test 1: Vérifier que les services tournent
echo "✓ TEST 1: État des Services"
docker compose ps --format "table {{.Service}}\t{{.Status}}" | grep -E "litellm|ollama|redis|prometheus|grafana"
echo ""

# Test 2: Vérifier les modèles exposés
echo "✓ TEST 2: Modèles Exposés"
curl -s http://localhost:4000/v1/models | python3 -c "
import sys, json
d = json.load(sys.stdin)
print(f'  Total: {len(d[\"data\"])} modèles')
for m in d['data']:
    print(f'    - {m[\"id\"]}')
"
echo ""

# Test 3: Vérifier la connexion Redis
echo "✓ TEST 3: Redis Connectivity"
REDIS_PING=$(docker exec linux_ia-redis-1 redis-cli ping 2>&1)
if [ "$REDIS_PING" = "PONG" ]; then
  echo "  [OK] Redis: Connecté"
  REDIS_KEYS=$(docker exec linux_ia-redis-1 redis-cli DBSIZE | grep -oE "[0-9]+" | head -1)
  echo "  Clés en cache: $REDIS_KEYS"
else
  echo "  [ERREUR] Redis: Erreur de connexion"
fi
echo ""

# Test 4: Vérifier Prometheus
echo "✓ TEST 4: Prometheus Metrics"
PROM_TARGETS=$(curl -s http://localhost:9090/api/v1/targets | python3 -c "
import sys, json
d = json.load(sys.stdin)
active = sum(1 for t in d['data']['activeTargets'] if t['health'] == 'up')
inactive = sum(1 for t in d['data']['activeTargets'] if t['health'] == 'down')
print(f'  [OK] Targets actifs: {active}')
if inactive > 0:
    print(f'  [ATTENTION] Targets inactifs: {inactive}')
" 2>/dev/null || echo "  ⚠️ Prometheus pas encore prêt")
echo ""

# Test 5: Tester une requête chat simple
echo "✓ TEST 5: Chat Request (Mistral)"
RESPONSE=$(curl -s -X POST http://localhost:4000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "mistral",
    "messages": [{"role": "user", "content": "2+2=?"}],
    "max_tokens": 30
  }' 2>/dev/null)

if echo "$RESPONSE" | grep -q '"content"'; then
  echo "  [OK] Réponse reçue"
  TOKENS=$(echo "$RESPONSE" | python3 -c "import sys, json; d=json.load(sys.stdin); print(d['usage']['total_tokens'])")
  echo "  Tokens utilisés: $TOKENS"
else
  echo "  [ERREUR] Erreur de requête"
fi
echo ""

# Test 6: Vérifier OpenWebUI
echo "✓ TEST 6: OpenWebUI Connectivity"
WEBUI_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3000)
if [ "$WEBUI_STATUS" = "200" ]; then
  echo "  [OK] OpenWebUI: Accessible (HTTP $WEBUI_STATUS)"
else
  echo "  [ERREUR] OpenWebUI: Erreur (HTTP $WEBUI_STATUS)"
fi
echo ""

# Test 7: Vérifier Grafana
echo "✓ TEST 7: Grafana Dashboard"
GRAFANA_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3001/api/health)
if [ "$GRAFANA_STATUS" = "200" ]; then
  echo "  [OK] Grafana: Accessible"
  echo "  Credentials: admin / admin"
else
  echo "  [ERREUR] Grafana: Non accessible (HTTP $GRAFANA_STATUS)"
fi
echo ""

echo "========================================================="
echo "Tests terminés!"
echo ""
echo "Dashboard: http://localhost:3001"
echo "Chat: http://localhost:3000"
echo "API: http://localhost:4000"
echo "Prometheus: http://localhost:9090"
