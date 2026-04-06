import pandas as pd
from collections import Counter

# Caminho do arquivo Excel
excel_file_path = "/home/danilo/Documentos/lotofacil_solucao_preditiva/dados_entrada/Lotofaciloficial.xlsx"
output_hot_cold_path = "/home/danilo/numeros_quentes_frios.txt"

try:
    # Carregar o arquivo Excel, pulando as 6 primeiras linhas (metadados e cabeçalho textual)
    df = pd.read_excel(excel_file_path, sheet_name=0, skiprows=6, header=None)

    # Renomear colunas para facilitar o acesso, assumindo 17 colunas (Concurso, Data, 15 Bolas)
    if len(df.columns) >= 17:
        df.columns = ["Concurso", "Data Sorteio"] + [f"Bola_{i}" for i in range(1, 16)] + [f"Extra_{i}" for i in range(1, len(df.columns) - 16)]
        dezena_cols = [f"Bola_{i}" for i in range(1, 16)]
    elif len(df.columns) == 15: # Caso o arquivo contenha apenas as 15 dezenas
        df.columns = [f"Bola_{i}" for i in range(1, 16)]
        dezena_cols = df.columns.tolist()
    else:
        print(f"Número de colunas ({len(df.columns)}) não é suficiente. Verifique o arquivo.")
        exit()

    # Remover linhas onde a coluna "Concurso" não é numérica (ex: a linha de cabeçalho que pode ter sido lida)
    df = df[pd.to_numeric(df["Concurso"], errors="coerce").notna()]
    df["Concurso"] = df["Concurso"].astype(int)

    # Converter todas as colunas de dezenas para numérico, tratando erros
    for col in dezena_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Ordenar por concurso em ordem decrescente para pegar os mais recentes primeiro
    df_sorted = df.sort_values(by="Concurso", ascending=False)

    # --- Números Quentes (últimos 5 sorteios) ---
    ultimos_5_concursos = df_sorted.head(5)
    numeros_quentes = set()
    for index, row in ultimos_5_concursos.iterrows():
        for col in dezena_cols:
            if pd.notna(row[col]):
                numeros_quentes.add(int(row[col]))

    # --- Números Frios (atrasados) ---
    todos_os_numeros = set(range(1, 26))
    atraso_numeros = {}

    for numero in todos_os_numeros:
        atraso = 0
        encontrado = False
        for index, row in df_sorted.iterrows():
            sorteados_neste_concurso = set()
            for col in dezena_cols:
                if pd.notna(row[col]):
                    sorteados_neste_concurso.add(int(row[col]))
            
            if numero in sorteados_neste_concurso:
                atraso_numeros[numero] = atraso
                encontrado = True
                break
            atraso += 1
        if not encontrado: # Se o número nunca saiu (improvável para dados completos)
             atraso_numeros[numero] = len(df_sorted)

    # Análise de repetição do último concurso
    ultimo_concurso = df_sorted.head(1)[dezena_cols].values[0]
    penultimo_concurso = df_sorted.iloc[1][dezena_cols].values if len(df_sorted) > 1 else []
    
    numeros_repetidos = [int(num) for num in ultimo_concurso if num in penultimo_concurso]
    numeros_novos = [int(num) for num in ultimo_concurso if num not in penultimo_concurso]

    # Análise de repetição nos últimos 10 concursos
    ultimos_10_concursos = df_sorted.head(10)[dezena_cols].values
    
    # Contar frequência de cada número nos últimos 10 concursos
    frequencia_10 = {}
    for numero in range(1, 26):
        frequencia_10[numero] = 0
    
    for bolas in ultimos_10_concursos:
        for bola in bolas:
            if pd.notna(bola):
                frequencia_10[int(bola)] += 1
    
    # Ordenar por frequência
    numeros_frequentes_10 = sorted(frequencia_10.items(), key=lambda x: x[1], reverse=True)

    # Análise de distribuição par/ímpar no último concurso
    pares_ultimo = sum(1 for num in ultimo_concurso if int(num) % 2 == 0)
    impares_ultimo = 15 - pares_ultimo

    # Salvar a análise em um arquivo de texto
    with open(output_hot_cold_path, "w") as f:
        f.write("Análise de Números Quentes e Frios da Lotofácil:\n\n")
        f.write("Números Quentes (presentes nos últimos 5 sorteios):\n")
        f.write(", ".join(map(str, sorted(list(numeros_quentes)))) + "\n\n")
        
        f.write("Números Frios (atraso em número de concursos):\n")
        # Ordenar os números frios pelo maior atraso
        numeros_frios_ordenados = sorted(atraso_numeros.items(), key=lambda item: item[1], reverse=True)
        for num, atr in numeros_frios_ordenados:
            f.write(f"Número {num:02d}: está atrasado há {atr} concurso(s)\n")

        f.write("\n\nAnálise de Repetição (Concurso {} vs {}):\n".format(df_sorted.head(1)["Concurso"].values[0], df_sorted.iloc[1]["Concurso"].values if len(df_sorted) > 1 else 'N/A'))
        f.write("Números que se repetiram do concurso anterior: {} ({} números)\n".format(sorted(numeros_repetidos), len(numeros_repetidos)))
        f.write("Números novos (não estavam no concurso anterior): {} ({} números)\n".format(sorted(numeros_novos), len(numeros_novos)))

        f.write("\n\nDistribuição Par/Ímpar no Último Concurso ({}):\n".format(df_sorted.head(1)["Concurso"].values[0]))
        f.write("Pares: {} números ({})\n".format(pares_ultimo, [int(num) for num in ultimo_concurso if int(num) % 2 == 0]))
        f.write("Ímpares: {} números ({})\n".format(impares_ultimo, [int(num) for num in ultimo_concurso if int(num) % 2 != 0]))

        f.write("\n\nNúmeros Mais Frequentes nos Últimos 10 Concursos:\n")
        for numero, freq in numeros_frequentes_10[:10]:  # Top 10 mais frequentes
            f.write("Número {:02d}: {} vezes ({:.0f}%)\n".format(numero, freq, (freq/10)*100))

    print(f"Análise de números quentes e frios salva em: {output_hot_cold_path}")
    print("\nConteúdo do arquivo de números quentes e frios:")
    with open(output_hot_cold_path, "r") as f_read:
        print(f_read.read())

except FileNotFoundError:
    print(f"Erro: Arquivo \'{excel_file_path}\' não encontrado.")
except Exception as e:
    print(f"Erro ao processar o arquivo Excel para números quentes/frios: {e}")

