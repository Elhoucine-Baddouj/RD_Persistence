#!/bin/bash
# Listener CLI Examples - Exemples d'utilisation des listeners avancés
# Location: server/examples/listener_examples.sh

echo "==========================================="
echo "Listener C2 - Examples de Commandes"
echo "==========================================="
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m'

API_BASE="http://localhost:8000/api/listeners"

# ============================================================
# 1. LISTE DES LISTENERS
# ============================================================
echo -e "${BLUE}1. Lister tous les listeners${NC}"
echo "Command:"
echo "  curl $API_BASE"
echo ""
echo "ou avec CLI:"
echo "  python listener_cli.py list"
echo ""

# ============================================================
# 2. CRÉER UN LISTENER DEPUIS JSON
# ============================================================
echo -e "${BLUE}2. Créer un listener MS365${NC}"
echo "Command:"
echo "  curl -X POST $API_BASE \\"
echo "    -H 'Content-Type: application/json' \\"
echo "    -d @examples/listener_ms365_advanced.json"
echo ""
echo "ou avec CLI:"
echo "  python listener_cli.py create examples/listener_ms365_advanced.json"
echo ""

# ============================================================
# 3. AFFICHER DÉTAILS D'UN LISTENER
# ============================================================
echo -e "${BLUE}3. Afficher détails d'un listener${NC}"
echo "Command:"
echo "  curl $API_BASE/listener_abc123"
echo ""
echo "ou avec CLI:"
echo "  python listener_cli.py show listener_abc123"
echo ""

# ============================================================
# 4. DÉMARRER/ARRÊTER UN LISTENER
# ============================================================
echo -e "${BLUE}4. Démarrer un listener${NC}"
echo "Command:"
echo "  curl -X POST $API_BASE/listener_abc123/start"
echo ""
echo "ou avec CLI:"
echo "  python listener_cli.py start listener_abc123"
echo ""

echo -e "${BLUE}5. Arrêter un listener${NC}"
echo "Command:"
echo "  curl -X POST $API_BASE/listener_abc123/stop"
echo ""
echo "ou avec CLI:"
echo "  python listener_cli.py stop listener_abc123"
echo ""

# ============================================================
# 5. STATISTIQUES
# ============================================================
echo -e "${BLUE}6. Voir les statistiques d'un listener${NC}"
echo "Command:"
echo "  curl $API_BASE/listener_abc123/stats"
echo ""
echo "ou avec CLI:"
echo "  python listener_cli.py stats listener_abc123"
echo ""

echo -e "${BLUE}7. Voir le résumé (tous les listeners)${NC}"
echo "Command:"
echo "  curl $API_BASE/status/summary"
echo ""
echo "ou avec CLI:"
echo "  python listener_cli.py summary"
echo ""

# ============================================================
# 6. PROFILS
# ============================================================
echo -e "${BLUE}8. Lister les profils disponibles${NC}"
echo "Command:"
echo "  curl $API_BASE/profiles/list"
echo ""
echo "ou avec CLI:"
echo "  python listener_cli.py profiles"
echo ""

echo -e "${BLUE}9. Appliquer un profil à un listener${NC}"
echo "Command:"
echo "  curl -X POST $API_BASE/profiles/apply/ms365/listener_abc123"
echo ""
echo "ou avec CLI:"
echo "  python listener_cli.py apply-profile ms365 listener_abc123"
echo ""

# ============================================================
# 7. RANDOMIZATION
# ============================================================
echo -e "${BLUE}10. Obtenir un User-Agent aléatoire${NC}"
echo "Command:"
echo "  curl $API_BASE/listener_abc123/user-agent"
echo ""

echo -e "${BLUE}11. Obtenir une URI aléatoire${NC}"
echo "Command:"
echo "  curl $API_BASE/listener_abc123/uri"
echo ""

echo -e "${BLUE}12. Obtenir les headers HTTP${NC}"
echo "Command:"
echo "  curl $API_BASE/listener_abc123/headers"
echo ""

# ============================================================
# 8. EXPORT/IMPORT
# ============================================================
echo -e "${BLUE}13. Exporter la configuration d'un listener${NC}"
echo "Command:"
echo "  curl $API_BASE/listener_abc123/export > my_listener_config.json"
echo ""
echo "ou avec CLI:"
echo "  python listener_cli.py export listener_abc123 -o config.json"
echo ""

echo -e "${BLUE}14. Importer une configuration${NC}"
echo "Command:"
echo "  curl -X POST $API_BASE/import \\"
echo "    -H 'Content-Type: application/json' \\"
echo "    -d @my_listener_config.json"
echo ""

# ============================================================
# 9. ERREURS & LOGS
# ============================================================
echo -e "${BLUE}15. Voir les erreurs d'un listener${NC}"
echo "Command:"
echo "  curl $API_BASE/listener_abc123/errors?limit=20"
echo ""
echo "ou avec CLI:"
echo "  python listener_cli.py errors listener_abc123 --limit 20"
echo ""

echo -e "${BLUE}16. Ajouter une erreur (logging)${NC}"
echo "Command:"
echo "  curl -X POST $API_BASE/listener_abc123/errors/add \\"
echo "    -H 'Content-Type: application/json' \\"
echo "    -d '{\"message\": \"Connection timeout after 10s\"}'"
echo ""

# ============================================================
# 10. SUPPRIMER
# ============================================================
echo -e "${BLUE}17. Supprimer un listener${NC}"
echo "Command:"
echo "  curl -X DELETE $API_BASE/listener_abc123"
echo ""
echo "ou avec CLI:"
echo "  python listener_cli.py delete listener_abc123"
echo ""

# ============================================================
# ADVANCED SETUP EXAMPLES
# ============================================================
echo ""
echo "==========================================="
echo "ADVANCED SETUP EXAMPLES"
echo "==========================================="
echo ""

# Example 1: Full setup with multiple listeners
echo -e "${GREEN}Example 1: Setup avec 2 listeners (Primary + Fallback)${NC}"
cat << 'EOF'

# 1. Créer listener principal MS365
curl -X POST http://localhost:8000/api/listeners \
  -H "Content-Type: application/json" \
  -d @examples/listener_ms365_advanced.json

# 2. Créer listener fallback AWS
curl -X POST http://localhost:8000/api/listeners \
  -H "Content-Type: application/json" \
  -d @examples/listener_aws_basic.json

# 3. Vérifier les deux listeners
curl http://localhost:8000/api/listeners | jq '.'

# 4. Démarrer les deux
curl -X POST http://localhost:8000/api/listeners/listener_1/start
curl -X POST http://localhost:8000/api/listeners/listener_2/start

# 5. Monitorer le résumé
watch 'curl http://localhost:8000/api/listeners/status/summary | jq .'

EOF

echo ""
echo -e "${GREEN}Example 2: Monitoring Dashboard${NC}"
cat << 'EOF'

# Loop pour monitorer les listeners toutes les 5 secondes
while true; do
  clear
  echo "=== Listeners Status ==="
  curl -s http://localhost:8000/api/listeners | jq '.[] | {id: .listener_id, name: .name, status: .status, agents: .stats.agents_connected}'
  echo ""
  echo "Last update: $(date)"
  sleep 5
done

EOF

echo ""
echo -e "${GREEN}Example 3: Agent Monitoring per Listener${NC}"
cat << 'EOF'

# Voir le nombre d'agents par listener
for listener in $(curl -s http://localhost:8000/api/listeners | jq -r '.[].listener_id'); do
  agents=$(curl -s http://localhost:8000/api/listeners/$listener/stats | jq '.agents_connected')
  tasks=$(curl -s http://localhost:8000/api/listeners/$listener/stats | jq '.tasks_sent')
  name=$(curl -s http://localhost:8000/api/listeners/$listener | jq -r '.name')
  echo "$name: $agents agents, $tasks tasks"
done

EOF

echo ""
echo -e "${GREEN}Example 4: Listener Health Check${NC}"
cat << 'EOF'

# Script de health check
check_listeners() {
  curl -s http://localhost:8000/api/listeners | jq '.[] | select(.status=="offline") | {name: .name, listener_id: .listener_id, status: .status, errors: .errors}'
}

# Lancer le check
check_listeners

# Relancer les listeners offline
for listener in $(curl -s http://localhost:8000/api/listeners | jq -r '.[] | select(.status=="offline") | .listener_id'); do
  echo "Restarting $listener..."
  curl -X POST http://localhost:8000/api/listeners/$listener/restart
done

EOF

echo ""
echo ""
echo -e "${BLUE}==========================================="
echo "Pour plus d'informations, voir LISTENER_ADVANCED.md"
echo "==========================================="
