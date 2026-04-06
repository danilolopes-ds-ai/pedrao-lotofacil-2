#!/bin/bash

# Definir diretório base
BASE_DIR="/home/danilo/Documentos/lotofacil_solucao_preditiva"
cd "$BASE_DIR"

echo "===== ATUALIZANDO DASHBOARD COM ABORDAGEM HÍBRIDA ====="

# 1. Executar o script de atualização original
echo "Executando atualização padrão..."
python3 "$BASE_DIR/atualizar_dashboard.py"

# 2. Gerar recomendações híbridas adaptativas
echo "Gerando recomendações híbridas adaptativas..."
python3 "$BASE_DIR/scripts/adaptive_recommendations.py"

# 3. Exibir resultados
echo "===== RESULTADOS ====="
echo "Jogos XGBoost (originais):"
head -n 5 "$BASE_DIR/dados_saida/jogos_recomendados.txt"
echo "..."
echo ""
echo "Jogos Híbridos Adaptativos:"
head -n 20 "$BASE_DIR/jogos_recomendados_adaptativos.txt"

echo ""
echo "===== ATUALIZAÇÃO COMPLETA ====="
echo "Os resultados completos estão disponíveis em:"
echo "- Jogos XGBoost: $BASE_DIR/dados_saida/jogos_recomendados.txt"
echo "- Jogos Híbridos: $BASE_DIR/jogos_recomendados_adaptativos.txt"
echo ""
echo "O dashboard foi atualizado e está pronto para uso."
echo "Execute ./iniciar_dashboard.sh para iniciar o dashboard."
