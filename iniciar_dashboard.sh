#!/bin/bash

# Definir diretório base
BASE_DIR="/home/danilo/Documentos/lotofacil_solucao_preditiva"
DASHBOARD_DIR="$BASE_DIR/lotofacil-dashboard"

# Cores para melhorar a visualização
GREEN="\033[0;32m"
BLUE="\033[0;34m"
YELLOW="\033[1;33m"
RED="\033[0;31m"
NC="\033[0m" # No Color

# Função para verificar se uma porta está em uso
check_port() {
    local port=$1
    netstat -tuln | grep -q ":$port "
    return $?
}

# Função para encontrar uma porta disponível
find_available_port() {
    local port=$1
    while check_port $port; do
        echo -e "${YELLOW}Porta $port está em uso, tentando a próxima...${NC}"
        port=$((port + 1))
    done
    echo $port
}

# Verificar se o usuário quer atualizar os dados antes de iniciar o dashboard
echo -e "${BLUE}=== SISTEMA PREDITIVO LOTOFÁCIL ===${NC}"
echo -e "${YELLOW}Deseja atualizar os dados antes de iniciar o dashboard? (s/n)${NC}"
read -r resposta

if [[ $resposta == "s" || $resposta == "S" ]]; then
    echo -e "${GREEN}Atualizando dados com a solução unificada...${NC}"
    
    # Executar o script da solução unificada
    bash "$BASE_DIR/atualizar_solucao_unificada.sh"
    
    echo -e "${GREEN}Dados atualizados com sucesso!${NC}"
    echo ""
fi

# Verificar se o diretório do dashboard existe
if [ ! -d "$DASHBOARD_DIR" ]; then
    echo -e "${RED}Erro: Diretório do dashboard não encontrado: $DASHBOARD_DIR${NC}"
    exit 1
fi

# Navegar para o diretório do dashboard
cd "$DASHBOARD_DIR"

# Encontrar uma porta disponível para o servidor Vite
PORT=$(find_available_port 5173)

# Iniciar o servidor Vite em segundo plano
echo -e "${GREEN}Iniciando o servidor Vite na porta $PORT...${NC}"
PORT=$PORT npm run dev &

# Armazenar o PID do servidor
SERVER_PID=$!

# Aguardar um pouco para o servidor iniciar
sleep 3

# Verificar se o servidor está rodando
if ! ps -p $SERVER_PID > /dev/null; then
    echo -e "${RED}Erro: Falha ao iniciar o servidor Vite.${NC}"
    exit 1
fi

# Abrir o navegador
echo -e "${GREEN}Abrindo o dashboard no navegador...${NC}"
xdg-open "http://localhost:$PORT" &

# Exibir mensagem de sucesso
echo -e "${GREEN}Dashboard iniciado com sucesso na porta $PORT.${NC}"
echo -e "${YELLOW}Pressione Ctrl+C para encerrar o servidor quando terminar.${NC}"

# Aguardar o usuário encerrar o script
wait $SERVER_PID
