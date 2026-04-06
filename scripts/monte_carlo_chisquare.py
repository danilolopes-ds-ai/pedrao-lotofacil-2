#!/usr/bin/env python3
import pandas as pd
import numpy as np
import re
from scipy.stats import chi2_contingency, chisquare
from collections import Counter

excel_file_path = "/home/danilo/Documentos/lotofacil_solucao_preditiva/dados_entrada/Lotofaciloficial.xlsx"
xgboost_results_path = "/home/danilo/xgboost_analise.txt"
monte_carlo_chi_square_path = "/home/danilo/monte_carlo_chi_quadrado.txt"

def carregar_dados_sorteios():
    df = pd.read_excel(excel_file_path, sheet_name=0, skiprows=6, header=None)
    if len(df.columns) >= 17:
        df.columns = ["Concurso", "Data Sorteio"] + [f"Bola_{i}" for i in range(1, 16)] + [f"Extra_{i}" for i in range(1, len(df.columns) - 16)]
        dezena_cols = [f"Bola_{i}" for i in range(1, 16)]
    elif len(df.columns) == 15:
        df.columns = [f"Bola_{i}" for i in range(1, 16)]
        df.insert(0, 'Concurso', range(1, len(df) + 1))
        dezena_cols = df.columns[1:].tolist() # Bolas são da 2a coluna em diante
    else:
        raise ValueError(f"Número de colunas ({len(df.columns)}) não é suficiente.")

    df = df[pd.to_numeric(df["Concurso"], errors="coerce").notna()].copy()
    df["Concurso"] = df["Concurso"].astype(int)
    for col in dezena_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    
    todos_numeros_sorteados_lista = []
    for index, row in df.iterrows():
        sorteados_neste_concurso = [int(row[col]) for col in dezena_cols if pd.notna(row[col])]
        if len(sorteados_neste_concurso) == 15:
            todos_numeros_sorteados_lista.extend(sorteados_neste_concurso)
    return todos_numeros_sorteados_lista, df, dezena_cols

def carregar_probabilidades_xgboost():
    probabilidades = {}
    try:
        with open(xgboost_results_path, "r") as f:
            content = f.readlines()
        
        capture = False
        for line in content:
            if "--- Previsões de Probabilidade para o Próximo Sorteio ---" in line:
                capture = True
                continue
            if capture:
                match = re.match(r"Dezena (\d+): ([\d.]+)", line)
                if match:
                    dezena = int(match.group(1))
                    prob = float(match.group(2))
                    probabilidades[dezena] = prob
        
        # Normalizar probabilidades se a soma não for 1 (para amostragem)
        # No entanto, para Lotofácil, selecionamos 15 números, então as probabilidades são individuais por número.
        # A simulação de Monte Carlo aqui será para estimar a probabilidade de acertar N pontos *dado um jogo específico*,
        # ou para gerar jogos baseados nas probabilidades individuais.
        # Para o teste de Chi-Quadrado, usaremos as frequências observadas dos sorteios históricos.

    except FileNotFoundError:
        print(f"Arquivo de resultados XGBoost não encontrado: {xgboost_results_path}")
    return probabilidades

def simulacao_monte_carlo(probabilidades_individuais, num_simulacoes=10000, numeros_por_jogo=15):
    if not probabilidades_individuais or len(probabilidades_individuais) != 25:
        return "Probabilidades individuais das dezenas não disponíveis ou incompletas para Monte Carlo.", None

    # Gerar jogos com base nas probabilidades individuais (amostragem ponderada)
    # Isso é complexo porque precisamos selecionar 15 dezenas distintas.
    # Uma abordagem mais simples é simular N sorteios baseados nas probabilidades e ver a distribuição de acertos de um jogo fixo.
    # Ou, gerar jogos aleatórios e ver a probabilidade de acerto deles.

    # Para este exemplo, vamos focar em estimar a probabilidade de acertar N pontos para um jogo gerado
    # com base nas probabilidades mais altas do XGBoost.
    
    # Selecionar as 15 dezenas com maior probabilidade XGBoost
    dezenas_ordenadas_prob = sorted(probabilidades_individuais.items(), key=lambda item: item[1], reverse=True)
    jogo_baseado_em_prob = [d[0] for d in dezenas_ordenadas_prob[:numeros_por_jogo]]

    acertos_contagem = Counter()
    numeros_disponiveis = list(range(1, 26))

    for _ in range(num_simulacoes):
        # Simular um sorteio aleatório (assumindo que a loteria é justa para esta parte da simulação)
        sorteio_simulado = set(np.random.choice(numeros_disponiveis, size=numeros_por_jogo, replace=False))
        acertos = len(set(jogo_baseado_em_prob).intersection(sorteio_simulado))
        acertos_contagem[acertos] += 1
    
    resultado_mc = [f"Simulação de Monte Carlo ({num_simulacoes} sorteios simulados) para o jogo {sorted(jogo_baseado_em_prob)}:"]
    for i in range(numeros_por_jogo + 1):
        if acertos_contagem[i] > 0:
            prob_acerto_i = (acertos_contagem[i] / num_simulacoes) * 100
            resultado_mc.append(f"- Probabilidade de acertar {i} pontos: {prob_acerto_i:.4f}% ({acertos_contagem[i]} vezes)")
    return "\n".join(resultado_mc), jogo_baseado_em_prob

def teste_chi_quadrado_frequencia(todos_numeros_sorteados_lista):
    if not todos_numeros_sorteados_lista:
        return "Dados de sorteios históricos não disponíveis para o Teste de Chi-Quadrado."

    frequencias_observadas = Counter(todos_numeros_sorteados_lista)
    total_numeros_sorteados = len(todos_numeros_sorteados_lista)
    num_sorteios = total_numeros_sorteados // 15 # Cada sorteio tem 15 números

    # Frequência esperada para cada número (1 a 25) se a distribuição for uniforme
    # Cada número tem uma chance de 15/25 de ser sorteado em um único sorteio.
    # Em N sorteios, a frequência esperada de um número é N * (15/25)
    frequencia_esperada_por_numero = (num_sorteios * 15) / 25 

    observado_array = []
    esperado_array = []
    
    resultado_chi = ["Teste de Aleatoriedade (Chi-Quadrado) para Frequência das Dezenas:"]
    resultado_chi.append(f"Total de sorteios analisados: {num_sorteios}")
    resultado_chi.append(f"Frequência esperada por dezena (se uniforme): {frequencia_esperada_por_numero:.2f}")
    resultado_chi.append("Dezena | Observado | Esperado")

    for i in range(1, 26):
        obs = frequencias_observadas.get(i, 0)
        observado_array.append(obs)
        esperado_array.append(frequencia_esperada_por_numero)
        resultado_chi.append(f"{i:02d}     | {obs:<9} | {frequencia_esperada_por_numero:.2f}")

    if not observado_array or not esperado_array:
         return "\n".join(resultado_chi) + "\nNão foi possível calcular o teste de Chi-Quadrado (arrays vazios)."

    # Verificar se há frequências esperadas muito baixas (geralmente > 5)
    if any(e < 5 for e in esperado_array):
        resultado_chi.append("\nAviso: Algumas frequências esperadas são menores que 5. O Teste de Chi-Quadrado pode não ser preciso.")

    try:
        chi2_stat, p_value = chisquare(f_obs=observado_array, f_exp=esperado_array)
        resultado_chi.append(f"\nEstatística Chi-Quadrado: {chi2_stat:.4f}")
        resultado_chi.append(f"P-valor: {p_value:.4f}")
        alpha = 0.05
        if p_value < alpha:
            resultado_chi.append(f"Conclusão (alpha={alpha}): Rejeita-se a hipótese nula. As frequências observadas diferem significativamente das esperadas (os sorteios podem não ser perfeitamente aleatórios em termos de frequência de dezenas).")
        else:
            resultado_chi.append(f"Conclusão (alpha={alpha}): Não se rejeita a hipótese nula. Não há evidência estatística suficiente para dizer que as frequências observadas diferem significativamente das esperadas (os sorteios são consistentes com aleatoriedade em termos de frequência de dezenas).")
    except Exception as e:
        resultado_chi.append(f"\nErro ao calcular o teste de Chi-Quadrado: {e}")
        
    return "\n".join(resultado_chi)

if __name__ == "__main__":
    todos_numeros_hist, _, _ = carregar_dados_sorteios()
    probabilidades_xgb = carregar_probabilidades_xgboost()

    resultados_finais_mc_chi = []

    # Simulação de Monte Carlo
    mc_output, _ = simulacao_monte_carlo(probabilidades_xgb)
    resultados_finais_mc_chi.append("--- Simulação de Monte Carlo ---")
    resultados_finais_mc_chi.append(mc_output)
    resultados_finais_mc_chi.append("\n")

    # Teste de Chi-Quadrado
    chi_output = teste_chi_quadrado_frequencia(todos_numeros_hist)
    resultados_finais_mc_chi.append("--- Teste de Aleatoriedade (Chi-Quadrado) ---")
    resultados_finais_mc_chi.append(chi_output)

    with open(monte_carlo_chi_square_path, "w") as f:
        for line in resultados_finais_mc_chi:
            f.write(line + "\n")
    
    print(f"Simulações de Monte Carlo e Teste de Chi-Quadrado concluídos. Resultados em {monte_carlo_chi_square_path}")
    # Para ver o conteúdo:
    # with open(monte_carlo_chi_square_path, "r") as f_read:
    # print(f_read.read())

