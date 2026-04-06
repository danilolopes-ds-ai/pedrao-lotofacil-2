# Solução Preditiva para Lotofácil

Este projeto contém um sistema completo para análise, predição e recomendação de jogos para a Lotofácil, incluindo um dashboard interativo para visualização e atualização dos dados.

## Visão Geral

A solução combina diversas técnicas de análise de dados e machine learning:

1. **Análise Estatística**: Frequência, números quentes/frios, distribuição par/ímpar
2. **Modelos Preditivos**: XGBoost, ARIMA, simulações de Monte Carlo
3. **Abordagem Híbrida Adaptativa**: Combinação de análises de curto e longo prazo
4. **Dashboard Interativo**: Visualização e atualização fácil dos dados

## Estrutura dos Arquivos

- `README.md`: Este arquivo de instruções.
- `dados_entrada/`: Contém o arquivo Excel com os resultados históricos da Lotofácil.
  - `Lotofaciloficial.xlsx`: Arquivo Excel com os resultados históricos.
- `scripts/`: Contém todos os scripts Python da solução.
  - `analyze_frequency.py`: Calcula a frequência de cada número.
  - `analyze_hot_cold.py`: Identifica números quentes e frios.
  - `analyze_distribution.py`: Analisa a distribuição de pares/ímpares e quadrantes.
  - `model_arima.py`: Aplica modelo ARIMA para análise de tendências.
  - `model_xgboost.py`: Treina modelos XGBoost para prever probabilidades.
  - `monte_carlo_chisquare.py`: Realiza simulações de Monte Carlo.
  - `adaptive_recommendations.py`: Gera recomendações adaptativas combinando abordagens.
  - `generate_hybrid_recommendations.py`: Gera recomendações híbridas.
  - `inicializar_historico.py`: Inicializa o histórico de desempenho.
- `lotofacil-dashboard/`: Contém o dashboard interativo desenvolvido com React e TypeScript.
- `resultados_finais/`: Contém os principais arquivos gerados pela execução dos scripts.
- `iniciar_dashboard.sh`: Script para iniciar o dashboard interativo.
- `atualizar_dashboard.py`: Script para atualizar o dashboard com novos resultados.
- `atualizar_solucao_unificada.sh`: Script principal que executa a solução preditiva unificada e adaptativa.
- `historico_desempenho.pkl`: Arquivo que armazena o histórico de desempenho das abordagens.
- `jogos_recomendados_adaptativos.txt`: Lista de jogos recomendados pela abordagem adaptativa.
- `jogos_recomendados_hibridos.txt`: Lista de jogos recomendados pela abordagem híbrida.

## Requisitos e Dependências

### Python (Backend)
- Python 3.8 ou superior
- Bibliotecas: pandas, numpy, matplotlib, scikit-learn, xgboost, statsmodels, openpyxl

### Node.js (Dashboard)
- Node.js 14.x ou superior
- npm 6.x ou superior

### Instalação

```bash
# Instalar dependências Python
pip install pandas numpy matplotlib scikit-learn xgboost statsmodels openpyxl

# Instalar dependências do Dashboard
cd lotofacil-dashboard
npm install
```

## Como Usar

### 1. Iniciar o Dashboard

A maneira mais simples de usar a solução é através do dashboard interativo:

```bash
./iniciar_dashboard.sh
```

Este script irá:
- Perguntar se você deseja atualizar os dados antes de iniciar o dashboard
- Iniciar o servidor do dashboard
- Abrir o navegador automaticamente

### 2. Adicionar Novos Resultados

Através do dashboard, você pode:
1. Clicar em "Adicionar Novo Resultado"
2. Preencher o número do concurso, data e números sorteados
3. Salvar o resultado

O sistema irá automaticamente:
- Atualizar o arquivo Excel com o novo resultado
- Executar todas as análises e modelos
- Gerar novas recomendações de jogos
- Atualizar o dashboard com os novos dados

### 3. Usar a Solução Unificada Adaptativa

A solução já está unificada e combina automaticamente:

- **5 jogos da abordagem XGBoost**: Foco em padrões de longo prazo (análise histórica completa)
- **5 jogos da abordagem inspirada no DeepSeek**: Foco em repetições recentes e distribuição par/ímpar

O sistema já aprendeu com o concurso 3388 e continuará se auto-ajustando com cada novo resultado, favorecendo a abordagem que tiver melhor desempenho.

```bash
# Para executar a atualização completa com a solução unificada
./atualizar_solucao_unificada.sh
```

## Aprendizado Contínuo

O sistema rastreia o desempenho de cada abordagem e se adapta automaticamente:

1. **Rastreamento de Acertos**: Registra quantos números foram acertados por cada abordagem
2. **Cálculo de Retorno**: Calcula o retorno financeiro de cada estratégia
3. **Ajuste de Pesos**: Favorece a abordagem com melhor desempenho

Após o concurso 3388, o sistema já ajustou os pesos para:
- XGBoost: 0.40 (antes era 0.50)
- Repetição: 0.40 (antes era 0.30)
- Atraso: 0.20 (mantido)

## Observações Importantes

- **Aleatoriedade**: A Lotofácil é um jogo de azar. As análises e previsões são baseadas em dados históricos, mas não há garantia de acertos futuros.

- **Atualização Regular**: Para melhores resultados, atualize o sistema após cada novo concurso da Lotofácil.

- **Formato do Excel**: O sistema espera que o arquivo Excel tenha o seguinte formato:
  - Coluna A = Concurso
  - Coluna B = Data Sorteio
  - Colunas C a Q = Bola1 a Bola15 (os 15 números sorteados)

