#!/usr/bin/env python3
import pandas as pd
import numpy as np
import json
import os
import random
from collections import Counter
import pickle
import datetime

# Configurações de caminhos
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCEL_FILE = os.path.join(BASE_DIR, 'dados_entrada', 'Lotofaciloficial.xlsx')
OUTPUT_FILE = os.path.join(BASE_DIR, 'jogos_recomendados_adaptativos.txt')
PERFORMANCE_FILE = os.path.join(BASE_DIR, 'historico_desempenho.pkl')
XGBOOST_PREDICTIONS_FILE = os.path.join(BASE_DIR, 'lotofacil-dashboard', 'public', 'data', 'dashboard_data.json')

# Configurações iniciais
PESOS_INICIAIS = {
    'xgboost': 0.5,    # Peso para o modelo XGBoost
    'repeticao': 0.3,  # Peso para repetição de números do último concurso
    'atraso': 0.2      # Peso para números atrasados
}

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

def carregar_jogos_xgboost():
    """Carrega os jogos recomendados pelo modelo XGBoost."""
    try:
        with open(XGBOOST_PREDICTIONS_FILE, 'r') as f:
            data = json.load(f)
        
        jogos_xgboost = data.get('jogosRecomendados', [])
        
        # Formatar os jogos para o formato esperado
        jogos_formatados = []
        for i, jogo in enumerate(jogos_xgboost):
            jogos_formatados.append({
                'id': i + 1,
                'numeros': jogo.get('numeros', []),
                'isPrincipal': jogo.get('isPrincipal', i == 0),
                'tipo': 'xgboost'
            })
        
        return jogos_formatados
    except Exception as e:
        print(f"Erro ao carregar jogos XGBoost: {e}")
        return []

def analisar_repeticoes(df, num_concursos=10):
    """Analisa padrões de repetição nos últimos concursos."""
    # Obter os últimos concursos
    ultimos_concursos = df.head(num_concursos)
    
    # Analisar repetição entre concursos consecutivos
    repeticoes = []
    for i in range(len(ultimos_concursos) - 1):
        concurso_atual = set()
        concurso_anterior = set()
        
        # Coletar dezenas do concurso atual
        for j in range(1, 16):
            if pd.notna(ultimos_concursos.iloc[i][f'Bola{j}']):
                concurso_atual.add(int(ultimos_concursos.iloc[i][f'Bola{j}']))
        
        # Coletar dezenas do concurso anterior
        for j in range(1, 16):
            if pd.notna(ultimos_concursos.iloc[i+1][f'Bola{j}']):
                concurso_anterior.add(int(ultimos_concursos.iloc[i+1][f'Bola{j}']))
        
        # Calcular intersecção
        if concurso_atual and concurso_anterior:
            repeticoes.append(len(concurso_atual.intersection(concurso_anterior)))
    
    media_repeticoes = sum(repeticoes) / len(repeticoes) if repeticoes else 0
    
    # Analisar frequência de cada número nos últimos concursos
    frequencias = Counter()
    for _, concurso in ultimos_concursos.iterrows():
        for j in range(1, 16):
            if pd.notna(concurso[f'Bola{j}']):
                frequencias[int(concurso[f'Bola{j}'])] += 1
    
    # Coletar dezenas do último concurso
    ultimo_concurso = []
    if not ultimos_concursos.empty:
        for j in range(1, 16):
            if pd.notna(ultimos_concursos.iloc[0][f'Bola{j}']):
                ultimo_concurso.append(int(ultimos_concursos.iloc[0][f'Bola{j}']))
    
    return {
        'media_repeticoes': media_repeticoes,
        'frequencias': frequencias,
        'ultimo_concurso': ultimo_concurso
    }

def analisar_distribuicao_par_impar(df, num_concursos=10):
    """Analisa a distribuição de números pares e ímpares nos últimos concursos."""
    ultimos_concursos = df.head(num_concursos)
    
    distribuicoes = []
    for _, concurso in ultimos_concursos.iterrows():
        numeros = []
        for j in range(1, 16):
            if pd.notna(concurso[f'Bola{j}']):
                numeros.append(int(concurso[f'Bola{j}']))
        
        if len(numeros) == 15:  # Garantir que temos 15 números
            pares = sum(1 for num in numeros if num % 2 == 0)
            impares = 15 - pares
            distribuicoes.append((pares, impares))
    
    # Contar frequência de cada distribuição
    contagem_distribuicoes = Counter(distribuicoes)
    distribuicao_mais_comum = (7, 8)  # Padrão mais comum (7 pares, 8 ímpares)
    
    if contagem_distribuicoes:
        distribuicao_mais_comum = contagem_distribuicoes.most_common(1)[0][0]
    
    return {
        'distribuicoes': distribuicoes,
        'mais_comum': distribuicao_mais_comum
    }

def analisar_atrasos(df):
    """Analisa o atraso de cada número (quantos concursos sem ser sorteado)."""
    atrasos = {}
    for numero in range(1, 26):
        atrasos[numero] = 0  # Inicializar com zero
        
        for i, concurso in enumerate(df.iterrows()):
            _, row = concurso
            
            # Verificar se o número está presente no concurso
            encontrado = False
            for j in range(1, 16):
                if pd.notna(row[f'Bola{j}']) and int(row[f'Bola{j}']) == numero:
                    encontrado = True
                    break
            
            if encontrado:
                atrasos[numero] = i
                break
            elif i == len(df) - 1:  # Se chegou ao último concurso sem encontrar
                atrasos[numero] = len(df)
    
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

def carregar_historico_desempenho():
    """Carrega o histórico de desempenho das diferentes abordagens."""
    if os.path.exists(PERFORMANCE_FILE):
        try:
            with open(PERFORMANCE_FILE, 'rb') as f:
                return pickle.load(f)
        except Exception as e:
            print(f"Erro ao carregar histórico de desempenho: {e}")
    
    # Se não existir ou ocorrer erro, criar novo histórico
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
        'pesos': PESOS_INICIAIS.copy(),
        'ultimo_concurso_avaliado': None
    }

def salvar_historico_desempenho(historico):
    """Salva o histórico de desempenho das diferentes abordagens."""
    try:
        with open(PERFORMANCE_FILE, 'wb') as f:
            pickle.dump(historico, f)
        print(f"Histórico de desempenho salvo em: {PERFORMANCE_FILE}")
    except Exception as e:
        print(f"Erro ao salvar histórico de desempenho: {e}")

def calcular_pesos_adaptativos(historico):
    """Calcula pesos adaptativos com base no desempenho histórico."""
    # Se não houver histórico suficiente, usar pesos iniciais
    if len(historico['xgboost']['acertos']) < 2 or len(historico['hibrido']['acertos']) < 2:
        return historico['pesos']
    
    # Calcular taxa de acerto média para cada abordagem
    taxa_acerto_xgboost = sum(historico['xgboost']['acertos']) / max(1, len(historico['xgboost']['acertos']))
    taxa_acerto_hibrido = sum(historico['hibrido']['acertos']) / max(1, len(historico['hibrido']['acertos']))
    
    # Calcular retorno financeiro
    retorno_xgboost = historico['xgboost']['premios'] / max(1, historico['xgboost']['total_jogos'] * 3.0)  # Custo de R$3,00 por jogo
    retorno_hibrido = historico['hibrido']['premios'] / max(1, historico['hibrido']['total_jogos'] * 3.0)
    
    # Calcular pontuação combinada
    pontuacao_xgboost = 0.7 * taxa_acerto_xgboost + 0.3 * retorno_xgboost
    pontuacao_hibrido = 0.7 * taxa_acerto_hibrido + 0.3 * retorno_hibrido
    
    # Normalizar pontuações
    soma_pontuacoes = pontuacao_xgboost + pontuacao_hibrido
    if soma_pontuacoes > 0:
        peso_xgboost = pontuacao_xgboost / soma_pontuacoes
        peso_hibrido = pontuacao_hibrido / soma_pontuacoes
    else:
        peso_xgboost = 0.5
        peso_hibrido = 0.5
    
    # Ajustar pesos
    pesos = {
        'xgboost': max(0.3, min(0.7, peso_xgboost)),  # Limitar entre 0.3 e 0.7
        'repeticao': max(0.2, min(0.5, peso_hibrido * 0.6)),
        'atraso': max(0.1, min(0.3, peso_hibrido * 0.4))
    }
    
    return pesos

def gerar_jogos_hibridos(num_jogos=5, pesos=None):
    """Gera jogos recomendados usando uma abordagem híbrida com pesos adaptativos."""
    if pesos is None:
        pesos = PESOS_INICIAIS
    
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
                
                # Pontuação combinada (pesos adaptativos)
                pontuacao = (pesos['xgboost'] * pontuacao_xgb) + \
                           (pesos['repeticao'] * pontuacao_frequencia) + \
                           (pesos['atraso'] * pontuacao_atraso)
                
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
            'isPrincipal': jogo_id == 1,
            'tipo': 'hibrido'
        })
    
    return jogos

def avaliar_desempenho(ultimo_resultado, jogos_anteriores, historico):
    """Avalia o desempenho dos jogos anteriores com base no último resultado."""
    if not jogos_anteriores or not ultimo_resultado:
        return historico
    
    # Verificar se já avaliamos este concurso
    ultimo_concurso = ultimo_resultado.get('concurso')
    if historico['ultimo_concurso_avaliado'] == ultimo_concurso:
        print(f"Concurso {ultimo_concurso} já foi avaliado. Pulando avaliação.")
        return historico
    
    # Números sorteados no último concurso
    numeros_sorteados = set(ultimo_resultado.get('numeros', []))
    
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
    
    # Atualizar último concurso avaliado
    historico['ultimo_concurso_avaliado'] = ultimo_concurso
    
    # Recalcular pesos adaptativos
    historico['pesos'] = calcular_pesos_adaptativos(historico)
    
    return historico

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

def salvar_jogos(jogos_xgboost, jogos_hibridos, historico):
    """Salva os jogos recomendados em um arquivo de texto."""
    # Combinar jogos
    todos_jogos = []
    
    # Adicionar jogos XGBoost
    for i, jogo in enumerate(jogos_xgboost):
        todos_jogos.append({
            'id': i + 1,
            'numeros': jogo.get('numeros', []),
            'isPrincipal': jogo.get('isPrincipal', False),
            'tipo': 'xgboost'
        })
    
    # Adicionar jogos híbridos
    for i, jogo in enumerate(jogos_hibridos):
        todos_jogos.append({
            'id': i + len(jogos_xgboost) + 1,
            'numeros': jogo.get('numeros', []),
            'repeticoes': jogo.get('repeticoes', 0),
            'pares': jogo.get('pares', 0),
            'impares': jogo.get('impares', 0),
            'isPrincipal': jogo.get('isPrincipal', False),
            'tipo': 'hibrido'
        })
    
    # Salvar em arquivo de texto
    with open(OUTPUT_FILE, 'w') as f:
        f.write("Lista de 10 Jogos Recomendados Adaptativos com 15 Números Cada:\n")
        f.write("-----------------------------------------------------\n")
        f.write("Nota: Esta lista combina 5 jogos da solução original (XGBoost) e 5 jogos da abordagem híbrida.\n")
        f.write("O sistema se adapta automaticamente com base no desempenho de cada abordagem.\n")
        f.write("A Lotofácil é um jogo de azar e não há garantias de ganho.\n\n")
        
        # Adicionar informações sobre pesos atuais
        f.write(f"Pesos adaptativos atuais:\n")
        f.write(f"- XGBoost: {historico['pesos']['xgboost']:.2f}\n")
        f.write(f"- Repetição: {historico['pesos']['repeticao']:.2f}\n")
        f.write(f"- Atraso: {historico['pesos']['atraso']:.2f}\n\n")
        
        # Adicionar estatísticas de desempenho
        if historico['xgboost']['total_jogos'] > 0:
            media_acertos_xgboost = sum(historico['xgboost']['acertos']) / len(historico['xgboost']['acertos']) if historico['xgboost']['acertos'] else 0
            retorno_xgboost = historico['xgboost']['premios'] / (historico['xgboost']['total_jogos'] * 3.0)
            
            f.write(f"Desempenho da abordagem XGBoost:\n")
            f.write(f"- Jogos avaliados: {historico['xgboost']['total_jogos']}\n")
            f.write(f"- Média de acertos: {media_acertos_xgboost:.2f}\n")
            f.write(f"- Prêmios acumulados: R$ {historico['xgboost']['premios']:.2f}\n")
            f.write(f"- Retorno sobre investimento: {retorno_xgboost:.2f}x\n\n")
        
        if historico['hibrido']['total_jogos'] > 0:
            media_acertos_hibrido = sum(historico['hibrido']['acertos']) / len(historico['hibrido']['acertos']) if historico['hibrido']['acertos'] else 0
            retorno_hibrido = historico['hibrido']['premios'] / (historico['hibrido']['total_jogos'] * 3.0)
            
            f.write(f"Desempenho da abordagem híbrida:\n")
            f.write(f"- Jogos avaliados: {historico['hibrido']['total_jogos']}\n")
            f.write(f"- Média de acertos: {media_acertos_hibrido:.2f}\n")
            f.write(f"- Prêmios acumulados: R$ {historico['hibrido']['premios']:.2f}\n")
            f.write(f"- Retorno sobre investimento: {retorno_hibrido:.2f}x\n\n")
        
        f.write("Lista de jogos recomendados:\n")
        f.write("-----------------------------------------------------\n")
        
        for jogo in todos_jogos:
            jogo_str = f"Jogo {jogo['id']:02d}"
            if jogo['isPrincipal']:
                jogo_str += " (Principal)"
            jogo_str += f" [{jogo['tipo'].upper()}]: {jogo['numeros']}"
            
            if jogo['tipo'] == 'hibrido':
                jogo_str += f" - {jogo['pares']} pares, {jogo['impares']} ímpares, {jogo['repeticoes']} repetições do último concurso"
            
            f.write(jogo_str + "\n")
    
    print(f"Jogos adaptativos recomendados salvos em: {OUTPUT_FILE}")
    
    # Exibir o conteúdo do arquivo
    with open(OUTPUT_FILE, 'r') as f:
        print("\nConteúdo do arquivo de jogos adaptativos:")
        print(f.read())

def main():
    """Função principal."""
    # Carregar dados
    df = carregar_dados()
    if df is None:
        print("Erro ao carregar dados. Abortando.")
        return
    
    # Ordenar por concurso (decrescente)
    df = df.sort_values('Concurso', ascending=False).reset_index(drop=True)
    
    # Carregar histórico de desempenho
    historico = carregar_historico_desempenho()
    
    # Obter último resultado
    ultimo_resultado = obter_ultimo_resultado(df)
    
    # Carregar jogos anteriores (se existirem)
    jogos_anteriores = []
    if os.path.exists(OUTPUT_FILE):
        try:
            with open(OUTPUT_FILE, 'r') as f:
                conteudo = f.read()
                
                # Extrair jogos anteriores
                import re
                padrao_jogo = r"Jogo \d+ \(.*?\) \[(.*?)\]: \[(.*?)\]"
                matches = re.findall(padrao_jogo, conteudo)
                
                for match in matches:
                    tipo, numeros_str = match
                    numeros = [int(n.strip()) for n in numeros_str.split(',')]
                    jogos_anteriores.append({
                        'numeros': numeros,
                        'tipo': tipo.lower()
                    })
        except Exception as e:
            print(f"Erro ao carregar jogos anteriores: {e}")
    
    # Avaliar desempenho dos jogos anteriores
    if jogos_anteriores and ultimo_resultado:
        historico = avaliar_desempenho(ultimo_resultado, jogos_anteriores, historico)
        salvar_historico_desempenho(historico)
    
    # Carregar jogos XGBoost
    jogos_xgboost = carregar_jogos_xgboost()
    
    # Gerar jogos híbridos com pesos adaptativos
    jogos_hibridos = gerar_jogos_hibridos(pesos=historico['pesos'])
    
    # Salvar jogos recomendados
    salvar_jogos(jogos_xgboost[:5], jogos_hibridos, historico)

if __name__ == "__main__":
    main()
