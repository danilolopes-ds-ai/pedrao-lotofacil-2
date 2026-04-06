#!/usr/bin/env python3
import pandas as pd
import numpy as np
import json
import os
import random
from collections import Counter

# Configurações de caminhos
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCEL_FILE = os.path.join(BASE_DIR, 'dados_entrada', 'Lotofaciloficial.xlsx')
OUTPUT_FILE = os.path.join(BASE_DIR, 'jogos_recomendados_hibridos.txt')

def carregar_dados():
    """Carrega os dados da Lotofácil do arquivo Excel."""
    try:
        # Pular as primeiras 6 linhas que contêm informações de cabeçalho
        df = pd.read_excel(EXCEL_FILE, skiprows=6, header=None)
        
        # Renomear colunas para facilitar o acesso
        colunas = ['Concurso', 'Data'] + [f'Bola{i}' for i in range(1, 16)] + ['Outros']
        df.columns = colunas + list(df.columns[len(colunas):])
        
        return df
    except Exception as e:
        print(f"Erro ao carregar dados: {e}")
        return None

def analisar_repeticoes(df, num_concursos=10):
    """Analisa padrões de repetição nos últimos concursos."""
    # Obter os últimos concursos
    ultimos_concursos = df.head(num_concursos)
    
    # Analisar repetição entre concursos consecutivos
    repeticoes = []
    for i in range(len(ultimos_concursos) - 1):
        concurso_atual = set(ultimos_concursos.iloc[i][f'Bola{j}'] for j in range(1, 16))
        concurso_anterior = set(ultimos_concursos.iloc[i+1][f'Bola{j}'] for j in range(1, 16))
        repeticoes.append(len(concurso_atual.intersection(concurso_anterior)))
    
    media_repeticoes = sum(repeticoes) / len(repeticoes) if repeticoes else 0
    
    # Analisar frequência de cada número nos últimos concursos
    frequencias = Counter()
    for _, concurso in ultimos_concursos.iterrows():
        for j in range(1, 16):
            frequencias[int(concurso[f'Bola{j}'])] += 1
    
    return {
        'media_repeticoes': media_repeticoes,
        'frequencias': frequencias,
        'ultimo_concurso': [int(ultimos_concursos.iloc[0][f'Bola{j}']) for j in range(1, 16)]
    }

def analisar_distribuicao_par_impar(df, num_concursos=10):
    """Analisa a distribuição de números pares e ímpares nos últimos concursos."""
    ultimos_concursos = df.head(num_concursos)
    
    distribuicoes = []
    for _, concurso in ultimos_concursos.iterrows():
        numeros = [int(concurso[f'Bola{j}']) for j in range(1, 16)]
        pares = sum(1 for num in numeros if num % 2 == 0)
        impares = 15 - pares
        distribuicoes.append((pares, impares))
    
    # Contar frequência de cada distribuição
    contagem_distribuicoes = Counter(distribuicoes)
    distribuicao_mais_comum = contagem_distribuicoes.most_common(1)[0][0]
    
    return {
        'distribuicoes': distribuicoes,
        'mais_comum': distribuicao_mais_comum
    }

def analisar_atrasos(df):
    """Analisa o atraso de cada número (quantos concursos sem ser sorteado)."""
    atrasos = {}
    for numero in range(1, 26):
        for i, concurso in enumerate(df.iterrows()):
            _, row = concurso
            if numero in [int(row[f'Bola{j}']) for j in range(1, 16)]:
                atrasos[numero] = i
                break
    
    return atrasos

def carregar_probabilidades_xgboost():
    """Carrega as probabilidades estimadas pelo modelo XGBoost."""
    try:
        with open('/home/danilo/xgboost_analise.txt', 'r') as f:
            conteudo = f.read()
            
        # Extrair probabilidades
        probabilidades = {}
        for linha in conteudo.split('\n'):
            if 'Dezena' in linha and ':' in linha:
                partes = linha.split(':')
                if len(partes) >= 2:
                    try:
                        dezena = int(partes[0].replace('Dezena', '').strip())
                        prob = float(partes[1].strip())
                        probabilidades[dezena] = prob
                    except:
                        pass
        
        return probabilidades
    except Exception as e:
        print(f"Erro ao carregar probabilidades XGBoost: {e}")
        return {}

def gerar_jogos_hibridos(num_jogos=10):
    """Gera jogos recomendados usando uma abordagem híbrida."""
    df = carregar_dados()
    if df is None:
        return []
    
    # Ordenar por concurso (decrescente)
    df = df.sort_values('Concurso', ascending=False).reset_index(drop=True)
    
    # Análises
    repeticoes = analisar_repeticoes(df)
    distribuicao = analisar_distribuicao_par_impar(df)
    atrasos = analisar_atrasos(df)
    probabilidades_xgb = carregar_probabilidades_xgboost()
    
    # Média de repetições arredondada para o inteiro mais próximo
    media_repeticoes = round(repeticoes['media_repeticoes'])
    
    # Distribuição par/ímpar mais comum
    pares_alvo, impares_alvo = distribuicao['mais_comum']
    
    # Último concurso
    ultimo_concurso = repeticoes['ultimo_concurso']
    
    # Jogos recomendados
    jogos = []
    
    for jogo_id in range(1, num_jogos + 1):
        # Determinar quantos números repetir do último concurso
        if jogo_id == 1:  # Para o jogo principal, usar exatamente a média de repetições
            num_repeticoes = media_repeticoes
        else:  # Para os outros jogos, variar um pouco
            num_repeticoes = max(5, min(12, media_repeticoes + random.randint(-2, 2)))
        
        # Selecionar números a repetir
        numeros_frequentes = sorted(repeticoes['frequencias'].items(), key=lambda x: x[1], reverse=True)
        candidatos_repeticao = [num for num, _ in numeros_frequentes if num in ultimo_concurso]
        
        # Se não houver números suficientes para repetir, ajustar
        if len(candidatos_repeticao) < num_repeticoes:
            num_repeticoes = len(candidatos_repeticao)
        
        # Selecionar números a repetir
        numeros_repetidos = random.sample(candidatos_repeticao, num_repeticoes)
        
        # Para os números restantes, combinar probabilidades XGBoost e atrasos
        numeros_restantes = []
        candidatos = []
        
        for numero in range(1, 26):
            if numero not in numeros_repetidos:
                # Calcular pontuação combinada
                pontuacao_xgb = probabilidades_xgb.get(numero, 0.5)  # Valor padrão se não encontrado
                pontuacao_atraso = 1 / (atrasos.get(numero, 1) + 1)  # Inverso do atraso (números mais atrasados têm pontuação menor)
                pontuacao_frequencia = repeticoes['frequencias'].get(numero, 0) / 10  # Normalizar para 0-1
                
                # Pontuação combinada (pesos ajustáveis)
                pontuacao = (0.5 * pontuacao_xgb) + (0.3 * pontuacao_atraso) + (0.2 * pontuacao_frequencia)
                
                candidatos.append((numero, pontuacao))
        
        # Ordenar candidatos por pontuação
        candidatos.sort(key=lambda x: x[1], reverse=True)
        
        # Selecionar números restantes
        numeros_restantes = [num for num, _ in candidatos[:15 - num_repeticoes]]
        
        # Combinar números repetidos e restantes
        jogo = sorted(numeros_repetidos + numeros_restantes)
        
        # Ajustar para distribuição par/ímpar alvo
        pares_atual = sum(1 for num in jogo if num % 2 == 0)
        impares_atual = 15 - pares_atual
        
        # Se necessário, ajustar a distribuição par/ímpar
        if pares_atual != pares_alvo:
            # Identificar números que precisam ser substituídos
            if pares_atual > pares_alvo:  # Muitos pares, substituir por ímpares
                pares_para_remover = random.sample([num for num in jogo if num % 2 == 0], pares_atual - pares_alvo)
                impares_para_adicionar = [num for num, _ in candidatos if num % 2 != 0 and num not in jogo][:pares_atual - pares_alvo]
                
                for i, num_remover in enumerate(pares_para_remover):
                    if i < len(impares_para_adicionar):
                        jogo.remove(num_remover)
                        jogo.append(impares_para_adicionar[i])
            else:  # Muitos ímpares, substituir por pares
                impares_para_remover = random.sample([num for num in jogo if num % 2 != 0], impares_atual - impares_alvo)
                pares_para_adicionar = [num for num, _ in candidatos if num % 2 == 0 and num not in jogo][:impares_atual - impares_alvo]
                
                for i, num_remover in enumerate(impares_para_remover):
                    if i < len(pares_para_adicionar):
                        jogo.remove(num_remover)
                        jogo.append(pares_para_adicionar[i])
        
        # Garantir que temos exatamente 15 números
        jogo = sorted(jogo)[:15]
        
        # Adicionar à lista de jogos
        jogos.append({
            'id': jogo_id,
            'numeros': jogo,
            'repeticoes': num_repeticoes,
            'pares': sum(1 for num in jogo if num % 2 == 0),
            'impares': 15 - sum(1 for num in jogo if num % 2 == 0),
            'isPrincipal': jogo_id == 1
        })
    
    return jogos

def salvar_jogos(jogos):
    """Salva os jogos recomendados em um arquivo de texto."""
    with open(OUTPUT_FILE, 'w') as f:
        f.write("Lista de 10 Jogos Recomendados Híbridos com 15 Números Cada:\n")
        f.write("-----------------------------------------------------\n")
        f.write("Nota: Estes jogos são sugestões baseadas em uma abordagem híbrida que combina análise de curto prazo (DeepSeek) e longo prazo (XGBoost).\n")
        f.write("A Lotofácil é um jogo de azar e não há garantias de ganho.\n\n")
        
        for jogo in jogos:
            jogo_str = f"Jogo {jogo['id']:02d}"
            if jogo['isPrincipal']:
                jogo_str += " (Principal)"
            jogo_str += f": {jogo['numeros']} - {jogo['pares']} pares, {jogo['impares']} ímpares, {jogo['repeticoes']} repetições do último concurso"
            f.write(jogo_str + "\n")
    
    print(f"Jogos híbridos recomendados salvos em: {OUTPUT_FILE}")
    
    # Exibir o conteúdo do arquivo
    with open(OUTPUT_FILE, 'r') as f:
        print("\nConteúdo do arquivo de jogos híbridos:")
        print(f.read())

def main():
    """Função principal."""
    jogos = gerar_jogos_hibridos()
    salvar_jogos(jogos)

if __name__ == "__main__":
    main()
