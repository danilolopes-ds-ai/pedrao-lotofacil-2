import pandas as pd
from collections import Counter

# Caminho do arquivo Excel
excel_file_path = "/home/danilo/Documentos/lotofacil_solucao_preditiva/dados_entrada/Lotofaciloficial.xlsx"
output_distribution_path = "/home/danilo/distribuicao_pares_impares_quadrantes.txt"

# Definição dos quadrantes para uma grade 5x5 (números de 1 a 25)
quadrantes = {
    "Q1 (Sup Esq)": [1, 2, 6, 7],
    "Q2 (Sup Dir)": [4, 5, 9, 10],
    "Q3 (Inf Esq)": [16, 17, 21, 22],
    "Q4 (Inf Dir)": [19, 20, 24, 25],
    "Central": [3, 8, 11, 12, 13, 14, 18, 23]
}

def analisar_distribuicoes():
    try:
        df = pd.read_excel(excel_file_path, sheet_name=0, skiprows=6, header=None)

        if len(df.columns) >= 17:
            df.columns = ["Concurso", "Data Sorteio"] + [f"Bola_{i}" for i in range(1, 16)] + [f"Extra_{i}" for i in range(1, len(df.columns) - 16)]
            dezena_cols = [f"Bola_{i}" for i in range(1, 16)]
        elif len(df.columns) == 15:
            df.columns = [f"Bola_{i}" for i in range(1, 16)]
            dezena_cols = df.columns.tolist()
        else:
            return f"Número de colunas ({len(df.columns)}) não é suficiente. Verifique o arquivo."

        df = df[pd.to_numeric(df["Concurso"], errors="coerce").notna()]
        if "Concurso" in df.columns:
            df["Concurso"] = df["Concurso"].astype(int)

        for col in dezena_cols:
            df[col] = pd.to_numeric(df[col], errors="coerce")

        distribuicao_par_impar = Counter()
        distribuicao_quadrantes_geral = Counter()
        contagem_por_quadrante_individual = {nome: Counter() for nome in quadrantes.keys()}

        total_sorteios_validos = 0

        for index, row in df.iterrows():
            numeros_sorteados = []
            for col in dezena_cols:
                if pd.notna(row[col]):
                    numeros_sorteados.append(int(row[col]))
            
            if len(numeros_sorteados) != 15:
                continue # Pula sorteios incompletos
            
            total_sorteios_validos += 1

            # Análise Par/Ímpar
            pares = sum(1 for num in numeros_sorteados if num % 2 == 0)
            impares = 15 - pares
            distribuicao_par_impar[(pares, impares)] += 1

            # Análise por Quadrantes
            contagem_quadrantes_sorteio = {nome: 0 for nome in quadrantes.keys()}
            for num in numeros_sorteados:
                for nome_quadrante, numeros_do_quadrante in quadrantes.items():
                    if num in numeros_do_quadrante:
                        contagem_quadrantes_sorteio[nome_quadrante] += 1
                        break # Número pertence a apenas um quadrante definido
            
            # Contagem da combinação de quantos números caíram em cada quadrante no sorteio
            combinacao_quadrantes_tuple = tuple(contagem_quadrantes_sorteio[nome] for nome in quadrantes.keys())
            distribuicao_quadrantes_geral[combinacao_quadrantes_tuple] += 1

            # Contagem individual de quantos números de um quadrante específico foram sorteados
            for nome_quadrante in quadrantes.keys():
                contagem_por_quadrante_individual[nome_quadrante][contagem_quadrantes_sorteio[nome_quadrante]] +=1

        with open(output_distribution_path, "w") as f:
            f.write(f"Análise da Distribuição de Pares/Ímpares e Dezenas por Quadrantes na Lotofácil (Total de {total_sorteios_validos} sorteios analisados):\n\n")
            
            f.write("Distribuição de Pares e Ímpares:\n")
            f.write("----------------------------------\n")
            if not distribuicao_par_impar:
                f.write("Nenhuma combinação par/ímpar encontrada.\n")
            else:
                for (p, i), contagem in sorted(distribuicao_par_impar.items(), key=lambda item: item[1], reverse=True):
                    percentual = (contagem / total_sorteios_validos) * 100
                    f.write(f"- {p} Pares e {i} Ímpares: {contagem} vezes ({percentual:.2f}%)\n")
            f.write("\n")

            f.write("Distribuição de Dezenas por Quadrantes (Contagem de dezenas sorteadas em cada quadrante por sorteio):\n")
            f.write("Legenda dos Quadrantes: Q1 (Sup Esq): {1,2,6,7}, Q2 (Sup Dir): {4,5,9,10}, Q3 (Inf Esq): {16,17,21,22}, Q4 (Inf Dir): {19,20,24,25}, Central: {3,8,11,12,13,14,18,23}\n")
            f.write("-----------------------------------------------------------------------------------------------------\n")
            if not distribuicao_quadrantes_geral:
                f.write("Nenhuma combinação de quadrantes encontrada.\n")
            else:
                # Cabeçalho para a tabela de distribuição geral por quadrantes
                header_quadrantes = " | ".join(quadrantes.keys())
                f.write(f"( {header_quadrantes} ) : Contagem (Percentual)\n")
                # Mostrar as top N combinações mais frequentes
                top_n = 20 
                for i, (combinacao, contagem) in enumerate(sorted(distribuicao_quadrantes_geral.items(), key=lambda item: item[1], reverse=True)):
                    if i >= top_n and top_n > 0:
                        f.write(f"... e outras {len(distribuicao_quadrantes_geral) - top_n} combinações.\n")
                        break
                    percentual = (contagem / total_sorteios_validos) * 100
                    combinacao_str = " | ".join(map(str, combinacao))
                    f.write(f"( {combinacao_str} ) : {contagem} vezes ({percentual:.2f}%)\n")
            f.write("\n")

            f.write("Frequência de Quantidade de Dezenas Sorteadas por Quadrante Individualmente:\n")
            f.write("-------------------------------------------------------------------------------\n")
            for nome_quadrante, contador_individual in contagem_por_quadrante_individual.items():
                f.write(f"\nQuadrante: {nome_quadrante} (contém {len(quadrantes[nome_quadrante])} dezenas)\n")
                if not contador_individual:
                    f.write("  Nenhuma contagem registrada para este quadrante.\n")
                else:
                    for qtd_sorteada, contagem in sorted(contador_individual.items()):
                        percentual = (contagem / total_sorteios_validos) * 100
                        f.write(f"  - {qtd_sorteada} dezenas sorteadas deste quadrante: {contagem} vezes ({percentual:.2f}%)\n")
            f.write("\nAnálise concluída.")

        return f"Análise de distribuição salva em: {output_distribution_path}"

    except FileNotFoundError:
        return f"Erro: Arquivo '{excel_file_path}' não encontrado."
    except Exception as e:
        return f"Erro ao processar o arquivo Excel para análise de distribuição: {e}"

if __name__ == "__main__":
    resultado = analisar_distribuicoes()
    print(resultado)
    if "salva em" in resultado:
        with open(output_distribution_path, "r") as f_read:
            print("\nConteúdo do arquivo de distribuição:")
            print(f_read.read())

