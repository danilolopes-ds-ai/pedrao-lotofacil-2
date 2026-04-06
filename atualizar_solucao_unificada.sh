#!/bin/bash

# Cores para melhorar a visualização
GREEN="\033[0;32m"
BLUE="\033[0;34m"
YELLOW="\033[1;33m"
RED="\033[0;31m"
NC="\033[0m" # No Color

# Definir diretório base
BASE_DIR="/home/danilo/Documentos/lotofacil_solucao_preditiva"
cd "$BASE_DIR"

echo -e "${BLUE}===== ATUALIZANDO SISTEMA PREDITIVO UNIFICADO LOTOFÁCIL =====${NC}"

# 1. Executar o script de atualização original
echo -e "${YELLOW}Passo 1: Executando atualização base e modelos preditivos...${NC}"
python3 "$BASE_DIR/atualizar_dashboard.py"

# 2. Gerar recomendações adaptativas unificadas
echo -e "${YELLOW}Passo 2: Gerando recomendações da solução unificada adaptativa...${NC}"
python3 "$BASE_DIR/scripts/adaptive_recommendations.py"

# 3. Exibir resultados
echo -e "${GREEN}===== RESULTADOS DA SOLUÇÃO UNIFICADA =====${NC}"
echo -e "${BLUE}Componente 1: 5 Jogos XGBoost (padrões de longo prazo)${NC}"
head -n 5 "$BASE_DIR/resultados_finais/jogos_recomendados_lotofacil.txt"
echo "..."
echo ""
echo -e "${BLUE}Componente 2: 5 Jogos Adaptativos (padrões de curto prazo)${NC}"
head -n 20 "$BASE_DIR/jogos_recomendados_adaptativos.txt"

echo ""
echo -e "${GREEN}===== ATUALIZAÇÃO COMPLETA =====${NC}"
echo "Os resultados completos da solução unificada estão disponíveis em:"
echo "- Componente 1 (XGBoost): $BASE_DIR/resultados_finais/jogos_recomendados_lotofacil.txt"
echo "- Solução Unificada Completa: $BASE_DIR/jogos_recomendados_adaptativos.txt"
echo ""
echo -e "${GREEN}O sistema preditivo unificado foi atualizado e está pronto para uso.${NC}"
echo -e "${YELLOW}Execute ./iniciar_dashboard.sh para visualizar o dashboard.${NC}"
