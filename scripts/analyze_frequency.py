import pandas as pd
from collections import Counter

# Caminho do arquivo Excel
excel_file_path = "/home/danilo/Documentos/lotofacil_solucao_preditiva/dados_entrada/Lotofaciloficial.xlsx"
output_frequency_path = "/home/danilo/frequencia_numeros.txt"

try:
    # Carregar o arquivo Excel
    # Pular as 5 linhas de metadados + 1 linha de cabeçalho textual ('bola 1', 'bola 2', etc.)
    # Portanto, skiprows=6. Como pulamos o cabeçalho textual, usamos header=None.
    df = pd.read_excel(excel_file_path, sheet_name=0, skiprows=6, header=None)

    # Verificar o número de colunas para garantir que temos os dados esperados
    # Esperamos: Concurso, Data, Bola1, ..., Bola15 (total 17 colunas) e possivelmente mais colunas com informações de ganhadores, etc.
    print(f"Número de colunas lidas: {len(df.columns)}")
    print("Primeiras linhas do DataFrame após skiprows=6 e header=None:")
    print(df.head().to_string())

    # Selecionar as colunas que contêm as dezenas sorteadas.
    # Se as primeiras duas colunas são Concurso e Data, as dezenas são das colunas de índice 2 a 16.
    if len(df.columns) >= 17:
        dezena_cols_indices = list(range(2, 17)) # Colunas de índice 2 a 16 (15 dezenas)
    elif len(df.columns) == 15: # Caso o arquivo contenha apenas as 15 dezenas
        dezena_cols_indices = list(range(0, 15))
    else:
        print(f"Número de colunas ({len(df.columns)}) não é suficiente para extrair 15 dezenas após Concurso e Data. Verifique o arquivo.")
        exit()

    # Coletar todos os números sorteados das colunas corretas
    todos_numeros_sorteados = []
    for col_idx in dezena_cols_indices:
        # Remover valores NaN, converter para string, depois para float e então para int para evitar erros com números como '25.0'
        # E também tratar possíveis erros de conversão para linhas que não são números
        numeros_col = pd.to_numeric(df[col_idx], errors='coerce') # Converte não numéricos para NaT/NaN
        numeros_validos = numeros_col.dropna().astype(int)
        todos_numeros_sorteados.extend(numeros_validos.tolist())

    # Calcular a frequência de cada número
    frequencia = Counter(todos_numeros_sorteados)

    # Salvar a frequência em um arquivo de texto
    with open(output_frequency_path, 'w') as f:
        f.write("Frequência de cada número sorteado na Lotofácil (1 a 25):\n")
        for num in range(1, 26):
            f.write(f"Número {num:02d}: {frequencia.get(num, 0)} vezes\n")
    
    print(f"Análise de frequência salva em: {output_frequency_path}")
    print("\nConteúdo do arquivo de frequência:")
    with open(output_frequency_path, 'r') as f_read:
        print(f_read.read())

except FileNotFoundError:
    print(f"Erro: Arquivo '{excel_file_path}' não encontrado.")
except Exception as e:
    print(f"Erro ao processar o arquivo Excel: {e}")

