#!/usr/bin/env python3
import pandas as pd
import numpy as np
import json
import os
import pickle
from collections import Counter

# Configurações de caminhos
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(BASE_DIR)
EXCEL_FILE = os.path.join(PARENT_DIR, 'dados_entrada', 'Lotofaciloficial.xlsx')
PERFORMANCE_FILE = os.path.join(PARENT_DIR, 'historico_desempenho.pkl')
JOGOS_ORIGINAIS_FILE = os.path.join(PARENT_DIR, 'resultados_finais', 'jogos_recomendados_lotofacil.txt')

def carregar_dados():
    """Carrega os dados da Lotofácil do arquivo Excel."""
    try:
        # Formato do arquivo Excel:
        # Coluna A = Concurso
        # Coluna B = Data Sorteio
        # Coluna C a Q = Bola1 a Bola15
        df = pd.read_excel(EXCEL_FILE)
        
        # Verificar se o DataFrame tem o formato esperado
        if df.shape[1] < 17:  # Pelo menos 17 colunas (Concurso, Data, 15 bolas)
            print(f"Formato do Excel inválido. Esperado pelo menos 17 colunas, encontrado {df.shape[1]}")
            return None
        
        # Criar novo DataFrame com as colunas que precisamos
        novo_df = pd.DataFrame()
        novo_df['Concurso'] = df.iloc[:, 0].values  # Coluna A = Concurso
        novo_df['Data'] = df.iloc[:, 1].values     # Coluna B = Data Sorteio
        
        # Extrair as 15 dezenas sorteadas para cada concurso (Colunas C a Q)
        for i in range(1, 16):
            novo_df[f'Bola{i}'] = df.iloc[:, i+1].values
        
        # Ordenar por concurso (decrescente)
        novo_df = novo_df.sort_values('Concurso', ascending=False).reset_index(drop=True)
        
        return novo_df
    except Exception as e:
        print(f"Erro ao carregar dados: {e}")
        return None

def obter_ultimo_resultado(df):
    """Obtém o último resultado da Lotofácil."""
    if df is None or df.empty:
        return None
    
    # Obter o concurso mais recente
    ultimo_concurso = df.iloc[0]
    
    # Extrair os números sorteados
    numeros = []
    for i in range(1, 16):
        if pd.notna(ultimo_concurso[f'Bola{i}']):
            numeros.append(int(ultimo_concurso[f'Bola{i}']))
    
    # Só retornar se tivermos 15 números
    if len(numeros) != 15:
        return None
    
    return {
        'concurso': ultimo_concurso['Concurso'],
        'data': ultimo_concurso['Data'],
        'numeros': numeros
    }

def carregar_jogos_originais():
    """Carrega os jogos recomendados do arquivo de texto."""
    jogos = []
    try:
        with open(JOGOS_ORIGINAIS_FILE, 'r') as f:
            linhas = f.readlines()
            
            for linha in linhas:
                if linha.startswith('Jogo '):
                    # Extrair números do jogo
                    numeros_str = linha.split(':')[1].strip()
                    numeros = [int(n.strip()) for n in numeros_str.split()]
                    
                    # Verificar se é o jogo principal
                    is_principal = 'Principal' in linha
                    
                    jogos.append({
                        'numeros': numeros,
                        'isPrincipal': is_principal,
                        'tipo': 'xgboost'
                    })
    except Exception as e:
        print(f"Erro ao carregar jogos originais: {e}")
    
    return jogos

def inicializar_historico_desempenho():
    """Inicializa o histórico de desempenho."""
    return {
        'xgboost': {
            'acertos': [],
            'total_jogos': 0,
            'premios': 0.0
        },
        'hibrido': {
            'acertos': [],
            'total_jogos': 0,
            'premios': 0.0
        },
        'pesos': {
            'xgboost': 0.5,
            'repeticao': 0.3,
            'atraso': 0.2
        },
        'ultimo_concurso_avaliado': None
    }

def avaliar_desempenho(ultimo_resultado, jogos_anteriores, historico=None):
    """Avalia o desempenho dos jogos anteriores com base no último resultado."""
    if historico is None:
        historico = inicializar_historico_desempenho()
    
    if not jogos_anteriores or not ultimo_resultado:
        return historico
    
    # Verificar se já avaliamos este concurso
    ultimo_concurso = ultimo_resultado.get('concurso')
    if historico['ultimo_concurso_avaliado'] == ultimo_concurso:
        print(f"Concurso {ultimo_concurso} já foi avaliado. Pulando avaliação.")
        return historico
    
    # Números sorteados no último concurso
    numeros_sorteados = set(ultimo_resultado.get('numeros', []))
    
    print(f"Avaliando desempenho para o concurso {ultimo_concurso}")
    print(f"Números sorteados: {sorted(list(numeros_sorteados))}")
    
    # Avaliar cada jogo
    for jogo in jogos_anteriores:
        numeros_jogo = set(jogo.get('numeros', []))
        acertos = len(numeros_jogo.intersection(numeros_sorteados))
        
        # Calcular prêmio (valores aproximados)
        premio = 0.0
        if acertos == 11:
            premio = 6.0
        elif acertos == 12:
            premio = 12.0
        elif acertos == 13:
            premio = 25.0
        elif acertos == 14:
            premio = 1500.0
        elif acertos == 15:
            premio = 1500000.0
        
        # Registrar desempenho
        tipo_jogo = jogo.get('tipo', 'xgboost')
        historico[tipo_jogo]['acertos'].append(acertos)
        historico[tipo_jogo]['total_jogos'] += 1
        historico[tipo_jogo]['premios'] += premio
        
        print(f"Jogo tipo {tipo_jogo.upper()}: {jogo.get('numeros')} - {acertos} acertos - Prêmio: R$ {premio:.2f}")
    
    # Atualizar último concurso avaliado
    historico['ultimo_concurso_avaliado'] = ultimo_concurso
    
    # Resumo
    for tipo in ['xgboost', 'hibrido']:
        if historico[tipo]['total_jogos'] > 0:
            media_acertos = sum(historico[tipo]['acertos']) / len(historico[tipo]['acertos'])
            print(f"\nDesempenho {tipo.upper()}:")
            print(f"- Total de jogos: {historico[tipo]['total_jogos']}")
            print(f"- Média de acertos: {media_acertos:.2f}")
            print(f"- Prêmios acumulados: R$ {historico[tipo]['premios']:.2f}")
    
    return historico

def salvar_historico_desempenho(historico):
    """Salva o histórico de desempenho das diferentes abordagens."""
    try:
        with open(PERFORMANCE_FILE, 'wb') as f:
            pickle.dump(historico, f)
        print(f"Histórico de desempenho salvo em: {PERFORMANCE_FILE}")
    except Exception as e:
        print(f"Erro ao salvar histórico de desempenho: {e}")

def main():
    """Função principal."""
    print("Avaliando desempenho para o concurso 3388...")
    
    # Carregar dados
    df = carregar_dados()
    if df is None:
        print("Erro ao carregar dados. Abortando.")
        return
    
    # Obter último resultado (concurso 3388)
    ultimo_resultado = obter_ultimo_resultado(df)
    if ultimo_resultado is None:
        print("Não foi possível obter o último resultado. Abortando.")
        return
    
    # Carregar jogos originais
    jogos_originais = carregar_jogos_originais()
    if not jogos_originais:
        print("Não foi possível carregar os jogos originais. Abortando.")
        return
    
    # Inicializar histórico de desempenho
    historico = inicializar_historico_desempenho()
    
    # Avaliar desempenho
    historico = avaliar_desempenho(ultimo_resultado, jogos_originais, historico)
    
    # Salvar histórico de desempenho
    salvar_historico_desempenho(historico)
    
    print("\nAvaliação concluída. O sistema agora aprendeu com o concurso 3388.")

if __name__ == "__main__":
    main()
