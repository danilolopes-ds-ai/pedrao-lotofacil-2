# Relatório Preditivo para Lotofácil

Este relatório apresenta uma análise estatística e preditiva para a Lotofácil, incluindo sugestões de jogos, análise de risco e visualizações. Lembre-se que jogos de loteria são inerentemente aleatórios e nenhuma previsão garante ganhos.

## 1. Jogos Recomendados

Lista de 10 Jogos Recomendados com 15 Números Cada:
-----------------------------------------------------
Nota: Estes jogos são sugestões baseadas nas probabilidades estimadas. A Lotofácil é um jogo de azar e não há garantias de ganho.
Jogo 01 (Top 15 Probabilidades): [1, 2, 4, 5, 6, 7, 10, 11, 14, 15, 18, 21, 22, 24, 25]
Jogo 02: [2, 4, 6, 7, 11, 12, 14, 15, 18, 20, 21, 22, 23, 24, 25]
Jogo 03: [1, 2, 4, 5, 6, 7, 9, 10, 11, 14, 15, 18, 21, 24, 25]
Jogo 04: [1, 2, 3, 4, 5, 6, 7, 10, 11, 14, 18, 20, 21, 22, 25]
Jogo 05: [1, 2, 5, 6, 7, 9, 10, 11, 14, 15, 18, 21, 22, 24, 25]
Jogo 06: [1, 3, 4, 7, 9, 10, 11, 12, 15, 18, 21, 22, 23, 24, 25]
Jogo 07: [1, 2, 3, 5, 6, 7, 10, 11, 12, 14, 15, 18, 21, 24, 25]
Jogo 08: [1, 2, 3, 4, 5, 6, 7, 9, 11, 12, 14, 15, 20, 21, 24]
Jogo 09: [2, 4, 5, 6, 7, 10, 11, 14, 15, 18, 20, 21, 22, 24, 25]
Jogo 10: [1, 2, 3, 4, 6, 7, 10, 11, 12, 14, 15, 18, 21, 22, 24]

## 2. Gráfico de Probabilidade Estimada por Dezena (XGBoost)

O gráfico abaixo mostra a probabilidade estimada pelo modelo XGBoost para cada dezena ser sorteada no próximo concurso. Dezenas com barras mais altas têm maior probabilidade estimada.

![Gráfico de Probabilidades](./probabilidades_dezenas.png)

(Arquivo da imagem: /home/danilo/probabilidades_dezenas.png)

## 3. Análise de Risco (Baseada em Simulação de Monte Carlo)

Análise de Risco (Probabilidade de Acertos Estimada por Monte Carlo):
---------------------------------------------------------------------
Nota: Esta análise utiliza os resultados da simulação de Monte Carlo. A simulação foi realizada para o jogo formado pelas 15 dezenas com maior probabilidade estimada pelo XGBoost.
A simulação de Monte Carlo foi realizada para o jogo: [1, 2, 4, 5, 6, 7, 10, 11, 14, 15, 18, 21, 22, 24, 25]
  - Acertar 11 pontos: 8.5200%
  - Acertar 12 pontos: 1.5900%
  - Acertar 13 pontos: 0.1100%

Lembre-se: A Lotofácil é um jogo de azar. Jogue com responsabilidade.

## 4. Detalhamento das Probabilidades Individuais Estimadas (XGBoost)

| Dezena | Probabilidade Estimada |
|--------|------------------------|
| 01     | 0.6666                 |
| 02     | 0.7941                 |
| 03     | 0.2964                 |
| 04     | 0.7579                 |
| 05     | 0.8404                 |
| 06     | 0.5247                 |
| 07     | 0.8612                 |
| 08     | 0.0627                 |
| 09     | 0.2131                 |
| 10     | 0.7156                 |
| 11     | 0.9244                 |
| 12     | 0.2490                 |
| 13     | 0.0914                 |
| 14     | 0.6530                 |
| 15     | 0.4910                 |
| 16     | 0.0770                 |
| 17     | 0.1483                 |
| 18     | 0.8673                 |
| 19     | 0.1680                 |
| 20     | 0.1746                 |
| 21     | 0.8322                 |
| 22     | 0.9723                 |
| 23     | 0.1777                 |
| 24     | 0.9732                 |
| 25     | 0.8828                 |

## 5. Considerações Finais

- As análises e previsões são baseadas em dados históricos e modelos estatísticos/machine learning. A natureza aleatória da Lotofácil implica que não há garantias de acerto.
- Os modelos podem capturar algumas tendências ou padrões históricos, mas eventos futuros podem não seguir esses padrões.
- Recomenda-se utilizar estas informações como um complemento à sua própria estratégia de jogo e sempre jogar com responsabilidade.
- Para uma análise mais aprofundada, consulte os arquivos de texto gerados nas etapas anteriores (frequência, números quentes/frios, distribuição, ARIMA, XGBoost, Monte Carlo/Chi-Quadrado, etc.).
