#!/usr/bin/env python3
import pandas as pd
import numpy as np
import re
from collections import Counter
import matplotlib
matplotlib.use("Agg") # Use Agg backend for non-interactive plotting
import matplotlib.pyplot as plt
import itertools

xgboost_results_path = "/home/danilo/xgboost_analise.txt"
monte_carlo_results_path = "/home/danilo/monte_carlo_chi_quadrado.txt"

output_jogos_recomendados_path = "/home/danilo/jogos_recomendados_lotofacil.txt"
output_grafico_probabilidades_path = "/home/danilo/probabilidades_dezenas.png"
output_analise_risco_path = "/home/danilo/analise_risco_lotofacil.txt"
output_relatorio_final_path = "/home/danilo/relatorio_final_lotofacil.md"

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
    except FileNotFoundError:
        print(f"Arquivo de resultados XGBoost não encontrado: {xgboost_results_path}")
    return probabilidades

def gerar_jogos_recomendados(probabilidades, num_jogos=10, num_dezenas=15):
    if not probabilidades or len(probabilidades) < num_dezenas:
        return ["Não foi possível gerar jogos: probabilidades insuficientes."], []

    dezenas_ordenadas = sorted(probabilidades.items(), key=lambda item: item[1], reverse=True)
    
    jogos = []
    texto_jogos = ["Lista de 10 Jogos Recomendados com 15 Números Cada:"]
    texto_jogos.append("-----------------------------------------------------")
    texto_jogos.append("Nota: Estes jogos são sugestões baseadas nas probabilidades estimadas. A Lotofácil é um jogo de azar e não há garantias de ganho.")

    # Jogo 1: As 15 dezenas com maior probabilidade
    jogo_principal = sorted([d[0] for d in dezenas_ordenadas[:num_dezenas]])
    jogos.append(jogo_principal)
    texto_jogos.append(f"Jogo 01 (Top 15 Probabilidades): {jogo_principal}")

    top_n_dezenas_para_variacao = [d[0] for d in dezenas_ordenadas[:20]] 
    if len(top_n_dezenas_para_variacao) < num_dezenas:
        top_n_dezenas_para_variacao = [d[0] for d in dezenas_ordenadas]

    rng = np.random.default_rng(seed=42)

    for i in range(1, num_jogos):
        if len(jogos) >= num_jogos:
            break
        novo_jogo = []
        if len(top_n_dezenas_para_variacao) >= num_dezenas:
            if i % 3 == 0 and len(top_n_dezenas_para_variacao) > num_dezenas + 2:
                base_jogo = rng.choice(jogo_principal, size=13, replace=False).tolist()
                dezenas_restantes_para_escolha = [d for d in top_n_dezenas_para_variacao if d not in base_jogo and d not in jogo_principal[:num_dezenas]]
                if len(dezenas_restantes_para_escolha) >= 2:
                    complemento = rng.choice(dezenas_restantes_para_escolha, size=2, replace=False).tolist()
                    novo_jogo = sorted(base_jogo + complemento)
            elif i % 2 == 0 and len(top_n_dezenas_para_variacao) > num_dezenas + 1:
                base_jogo = rng.choice(jogo_principal, size=14, replace=False).tolist()
                dezenas_restantes_para_escolha = [d for d in top_n_dezenas_para_variacao if d not in base_jogo and d not in jogo_principal[:num_dezenas]]
                if len(dezenas_restantes_para_escolha) >= 1:
                    complemento = rng.choice(dezenas_restantes_para_escolha, size=1, replace=False).tolist()
                    novo_jogo = sorted(base_jogo + complemento)
            else: 
                novo_jogo = sorted(rng.choice(top_n_dezenas_para_variacao, size=num_dezenas, replace=False).tolist())
        else: 
            novo_jogo = sorted(rng.choice(list(probabilidades.keys()), size=num_dezenas, replace=False).tolist())

        is_duplicate = False
        for existing_jogo in jogos:
            if Counter(existing_jogo) == Counter(novo_jogo):
                is_duplicate = True
                break
        if not is_duplicate and len(novo_jogo) == num_dezenas:
            jogos.append(novo_jogo)
            texto_jogos.append(f"Jogo {len(jogos):02d}: {novo_jogo}")
        elif len(novo_jogo) == num_dezenas: 
            temp_jogo = list(jogo_principal)
            if len(top_n_dezenas_para_variacao) > num_dezenas:
                idx_to_replace = rng.choice(len(temp_jogo))
                candidates_for_replacement = [d for d in top_n_dezenas_para_variacao if d not in temp_jogo]
                if candidates_for_replacement:
                    temp_jogo[idx_to_replace] = rng.choice(candidates_for_replacement)
                    novo_jogo = sorted(temp_jogo)
                    is_duplicate_after_replace = False
                    for existing_jogo in jogos:
                        if Counter(existing_jogo) == Counter(novo_jogo):
                            is_duplicate_after_replace = True
                            break
                    if not is_duplicate_after_replace:
                         jogos.append(novo_jogo)
                         texto_jogos.append(f"Jogo {len(jogos):02d} (variação): {novo_jogo}")
    
    while len(jogos) < num_jogos and len(top_n_dezenas_para_variacao) >= num_dezenas:
        try:
            combinacao = sorted(rng.choice(top_n_dezenas_para_variacao, size=num_dezenas, replace=False).tolist())
            is_duplicate = False
            for existing_jogo in jogos:
                if Counter(existing_jogo) == Counter(combinacao):
                    is_duplicate = True
                    break
            if not is_duplicate:
                jogos.append(combinacao)
                texto_jogos.append(f"Jogo {len(jogos):02d} (aleatório do Top {len(top_n_dezenas_para_variacao)}): {combinacao}")
            else: 
                break 
        except ValueError: 
            break

    with open(output_jogos_recomendados_path, "w") as f:
        for line in texto_jogos:
            f.write(line + "\n")
    return texto_jogos, jogos

def gerar_grafico_probabilidades(probabilidades):
    if not probabilidades:
        return "Probabilidades não disponíveis para gerar gráfico."
    
    dezenas = list(probabilidades.keys())
    probs = list(probabilidades.values())
    
    sorted_indices = np.argsort(dezenas)
    dezenas_sorted = np.array(dezenas)[sorted_indices]
    probs_sorted = np.array(probs)[sorted_indices]

    plt.figure(figsize=(12, 7))
    bars = plt.bar(dezenas_sorted, probs_sorted, color='skyblue')
    plt.xlabel("Dezena")
    plt.ylabel("Probabilidade Estimada (XGBoost)")
    plt.title("Probabilidade Estimada por Dezena para o Próximo Sorteio da Lotofácil")
    plt.xticks(np.arange(1, 26, 1))
    plt.yticks(np.arange(0, max(probs_sorted) * 1.1 if probs_sorted.size > 0 else 0.1, 0.05))
    plt.grid(axis='y', linestyle='--')
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2.0, yval + 0.005, f'{yval:.3f}', ha='center', va='bottom')

    plt.savefig(output_grafico_probabilidades_path)
    plt.close()
    return f"Gráfico de probabilidades salvo em: {output_grafico_probabilidades_path}"

def analisar_risco_monte_carlo(jogo_principal_recomendado):
    texto_analise_risco = ["Análise de Risco (Probabilidade de Acertos Estimada por Monte Carlo):"]
    texto_analise_risco.append("---------------------------------------------------------------------")
    texto_analise_risco.append("Nota: Esta análise utiliza os resultados da simulação de Monte Carlo. A simulação foi realizada para o jogo formado pelas 15 dezenas com maior probabilidade estimada pelo XGBoost.")
    
    mc_sim_results_for_jogo = []
    jogo_simulado_no_mc_str = "Não identificado"
    try:
        with open(monte_carlo_results_path, "r") as f:
            content = f.read()
        
        match_jogo_mc = re.search(r"Simulação de Monte Carlo \(.*\) para o jogo (\[.*\]):", content)
        if match_jogo_mc:
            jogo_simulado_no_mc_str = match_jogo_mc.group(1)
            try:
                # Tenta converter para lista de inteiros para verificar se é o mesmo jogo principal
                jogo_simulado_lista = sorted(list(map(int, eval(jogo_simulado_no_mc_str))))
                if Counter(jogo_simulado_lista) != Counter(sorted(jogo_principal_recomendado)):
                    texto_analise_risco.append(f"Atenção: O jogo principal recomendado ({sorted(jogo_principal_recomendado)}) difere do jogo explicitamente simulado no arquivo Monte Carlo ({jogo_simulado_lista}). As probabilidades de acerto abaixo referem-se ao jogo {jogo_simulado_lista}.")
                else:
                    texto_analise_risco.append(f"A simulação de Monte Carlo foi realizada para o jogo: {jogo_simulado_no_mc_str}")
            except:
                 texto_analise_risco.append(f"Não foi possível validar o jogo simulado ({jogo_simulado_no_mc_str}) com o jogo principal recomendado. As probabilidades abaixo referem-se ao jogo mencionado no arquivo Monte Carlo.")
        else:
            texto_analise_risco.append("Não foi possível identificar o jogo específico simulado no arquivo Monte Carlo. As probabilidades abaixo são genéricas da simulação.")

        matches_prob_acerto = re.findall(r"- Probabilidade de acertar (\d+) pontos: ([\d.]+)%", content)
        if not matches_prob_acerto:
            mc_sim_results_for_jogo.append("  - Nenhuma probabilidade de acerto encontrada no arquivo de simulação.")
        else:
            for match in matches_prob_acerto:
                pontos = int(match[0])
                prob_percent = float(match[1])
                if pontos >= 11: # Focar nos prêmios
                    mc_sim_results_for_jogo.append(f"  - Acertar {pontos} pontos: {prob_percent:.4f}%")
            if not any(res.startswith("  - Acertar") for res in mc_sim_results_for_jogo):
                 mc_sim_results_for_jogo.append("  - Nenhuma probabilidade de acerto para 11 ou mais pontos encontrada na simulação.")

    except FileNotFoundError:
        texto_analise_risco.append(f"Arquivo de simulação Monte Carlo não encontrado: {monte_carlo_results_path}")
        mc_sim_results_for_jogo.append("  - Dados da simulação de Monte Carlo não disponíveis.")
    except Exception as e:
        texto_analise_risco.append(f"Erro ao ler ou processar o arquivo Monte Carlo: {str(e)}")
        mc_sim_results_for_jogo.append("  - Erro ao processar dados da simulação.")

    if mc_sim_results_for_jogo:
        texto_analise_risco.extend(mc_sim_results_for_jogo)
    
    texto_analise_risco.append("\nLembre-se: A Lotofácil é um jogo de azar. Jogue com responsabilidade.")
    
    with open(output_analise_risco_path, "w") as f:
        for line in texto_analise_risco:
            f.write(line + "\n")
    return texto_analise_risco

def gerar_relatorio_final(texto_jogos, texto_grafico, texto_analise_risco, probabilidades_xgb):
    with open(output_relatorio_final_path, "w") as f:
        f.write("# Relatório Preditivo para Lotofácil\n\n")
        f.write("Este relatório apresenta uma análise estatística e preditiva para a Lotofácil, incluindo sugestões de jogos, análise de risco e visualizações. Lembre-se que jogos de loteria são inerentemente aleatórios e nenhuma previsão garante ganhos.\n\n")
        
        f.write("## 1. Jogos Recomendados\n\n")
        for line in texto_jogos:
            f.write(line + "\n")
        f.write("\n")

        f.write("## 2. Gráfico de Probabilidade Estimada por Dezena (XGBoost)\n\n")
        f.write(f"O gráfico abaixo mostra a probabilidade estimada pelo modelo XGBoost para cada dezena ser sorteada no próximo concurso. Dezenas com barras mais altas têm maior probabilidade estimada.\n\n")
        f.write(f"![Gráfico de Probabilidades](./{output_grafico_probabilidades_path.split('/')[-1]})\n\n") 
        f.write(f"(Arquivo da imagem: {output_grafico_probabilidades_path})\n\n")

        f.write("## 3. Análise de Risco (Baseada em Simulação de Monte Carlo)\n\n")
        for line in texto_analise_risco:
            f.write(line + "\n")
        f.write("\n")
        
        f.write("## 4. Detalhamento das Probabilidades Individuais Estimadas (XGBoost)\n\n")
        f.write("| Dezena | Probabilidade Estimada |\n")
        f.write("|--------|------------------------|\n")
        for dezena, prob in sorted(probabilidades_xgb.items()):
            f.write(f"| {dezena:02d}     | {prob:.4f}                 |\n")
        f.write("\n")

        f.write("## 5. Considerações Finais\n\n")
        f.write("- As análises e previsões são baseadas em dados históricos e modelos estatísticos/machine learning. A natureza aleatória da Lotofácil implica que não há garantias de acerto.\n")
        f.write("- Os modelos podem capturar algumas tendências ou padrões históricos, mas eventos futuros podem não seguir esses padrões.\n")
        f.write("- Recomenda-se utilizar estas informações como um complemento à sua própria estratégia de jogo e sempre jogar com responsabilidade.\n")
        f.write("- Para uma análise mais aprofundada, consulte os arquivos de texto gerados nas etapas anteriores (frequência, números quentes/frios, distribuição, ARIMA, XGBoost, Monte Carlo/Chi-Quadrado, etc.).\n")

    return f"Relatório final gerado em: {output_relatorio_final_path}"

if __name__ == "__main__":
    print("Iniciando geração do relatório final revisado...")
    probabilidades = carregar_probabilidades_xgboost()
    
    texto_jogos_gerados, jogos_obj = gerar_jogos_recomendados(probabilidades)
    print("Jogos recomendados gerados.")
    
    msg_grafico = gerar_grafico_probabilidades(probabilidades)
    print(msg_grafico)
    
    # Passar o jogo principal (jogos_obj[0]) para a análise de risco
    texto_risco = analisar_risco_monte_carlo(jogos_obj[0] if jogos_obj else [])
    print("Análise de risco gerada.")

    msg_relatorio = gerar_relatorio_final(texto_jogos_gerados, msg_grafico, texto_risco, probabilidades)
    print(msg_relatorio)

    print("\nConteúdo dos Jogos Recomendados (Revisado):")
    with open(output_jogos_recomendados_path, "r") as f: print(f.read())
    print("\nConteúdo da Análise de Risco (Revisado):")
    with open(output_analise_risco_path, "r") as f: print(f.read())
    print(f"\nVerifique o gráfico em: {output_grafico_probabilidades_path}")
    print(f"Verifique o relatório final em: {output_relatorio_final_path}")

