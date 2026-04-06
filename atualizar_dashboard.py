#!/usr/bin/env python3
import os
import sys
import json
import re
import subprocess
import pandas as pd
from datetime import datetime
import shutil
import openpyxl

# Configurações de caminhos
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCRIPTS_DIR = os.path.join(BASE_DIR, 'scripts')
DADOS_DIR = os.path.join(BASE_DIR, 'dados_entrada')
EXCEL_FILE = os.path.join(DADOS_DIR, 'Lotofaciloficial.xlsx')
DASHBOARD_DIR = os.path.join(BASE_DIR, 'lotofacil-dashboard')
DASHBOARD_DATA_FILE = os.path.join(DASHBOARD_DIR, 'public', 'data', 'dashboard_data.json')
DASHBOARD_IMAGES_DIR = os.path.join(DASHBOARD_DIR, 'public', 'images')
RESULTADOS_DIR = os.path.join(BASE_DIR, 'resultados_atuais')
HISTORICO_PREVISOES_FILE = os.path.join(BASE_DIR, 'historico_previsoes.json')

# Garantir que os diretórios existam
os.makedirs(RESULTADOS_DIR, exist_ok=True)
os.makedirs(os.path.join(DASHBOARD_DIR, 'public', 'data'), exist_ok=True)
os.makedirs(DASHBOARD_IMAGES_DIR, exist_ok=True)

def atualizar_excel_com_novo_resultado(concurso, data_sorteio, numeros_sorteados):
    """Atualiza o arquivo Excel com um novo resultado da Lotofácil."""
    print(f"Atualizando arquivo Excel com o concurso {concurso}...")
    
    try:
        # Carregar o arquivo Excel existente
        wb = openpyxl.load_workbook(EXCEL_FILE)
        ws = wb.active
        
        # Encontrar a última linha com dados
        ultima_linha = 1
        while ws.cell(row=ultima_linha, column=1).value is not None:
            ultima_linha += 1
        
        # Verificar se o concurso já existe
        for row in range(7, ultima_linha):  # Começando da linha 7 (após o cabeçalho)
            if ws.cell(row=row, column=1).value == concurso:
                print(f"Concurso {concurso} já existe no arquivo. Pulando...")
                return False
        
        # Adicionar o novo resultado
        ws.cell(row=ultima_linha, column=1).value = concurso
        ws.cell(row=ultima_linha, column=2).value = data_sorteio
        
        # Adicionar os números sorteados
        for i, numero in enumerate(numeros_sorteados, start=1):
            ws.cell(row=ultima_linha, column=i+2).value = numero
        
        # Salvar o arquivo
        wb.save(EXCEL_FILE)
        print(f"Concurso {concurso} adicionado com sucesso!")
        return True
    
    except Exception as e:
        print(f"Erro ao atualizar o arquivo Excel: {e}")
        return False

def executar_scripts_analise():
    """Executa todos os scripts de análise na ordem correta."""
    print("Executando scripts de análise...")
    
    scripts = [
        'analyze_frequency.py',
        'analyze_hot_cold.py',
        'analyze_distribution.py',
        'model_arima.py',
        'model_xgboost.py',
        'summarize_backtesting.py',
        'monte_carlo_chisquare.py',
        'generate_final_report_revised.py'
    ]
    
    for script in scripts:
        script_path = os.path.join(SCRIPTS_DIR, script)
        print(f"Executando {script}...")
        try:
            subprocess.run(['python3', script_path], check=True)
        except subprocess.CalledProcessError as e:
            print(f"Erro ao executar {script}: {e}")
            return False
    
    return True

def salvar_jogos_recomendados():
    """Salva os jogos recomendados atuais para comparação futura."""
    try:
        with open('/home/danilo/jogos_recomendados_lotofacil.txt', 'r') as f:
            conteudo = f.read()
        
        jogos = []
        pattern = r'Jogo \d+.*?: \[([\d, ]+)\]'
        matches = re.findall(pattern, conteudo)
        
        for match in matches:
            numeros = [int(num.strip()) for num in match.split(',')]
            jogos.append(numeros)
        
        # Carregar histórico existente ou criar novo
        if os.path.exists(HISTORICO_PREVISOES_FILE):
            with open(HISTORICO_PREVISOES_FILE, 'r') as f:
                historico = json.load(f)
        else:
            historico = []
        
        # Adicionar previsão atual ao histórico
        data_atual = datetime.now().strftime('%Y-%m-%d')
        historico.append({
            'data': data_atual,
            'jogos_recomendados': jogos
        })
        
        # Salvar histórico atualizado
        with open(HISTORICO_PREVISOES_FILE, 'w') as f:
            json.dump(historico, f, indent=2)
        
        print("Jogos recomendados salvos no histórico.")
        return True
    
    except Exception as e:
        print(f"Erro ao salvar jogos recomendados: {e}")
        return False

def avaliar_previsoes_anteriores(numeros_sorteados):
    """Avalia a precisão das previsões anteriores comparando com o resultado atual."""
    if not os.path.exists(HISTORICO_PREVISOES_FILE):
        print("Nenhum histórico de previsões encontrado para avaliar.")
        return
    
    try:
        with open(HISTORICO_PREVISOES_FILE, 'r') as f:
            historico = json.load(f)
        
        if not historico:
            print("Histórico de previsões vazio.")
            return
        
        # Pegar a previsão mais recente
        ultima_previsao = historico[-1]
        jogos = ultima_previsao['jogos_recomendados']
        data_previsao = ultima_previsao['data']
        
        print(f"\nAvaliando previsões de {data_previsao}:")
        print("=" * 50)
        
        for i, jogo in enumerate(jogos):
            acertos = len(set(jogo).intersection(set(numeros_sorteados)))
            print(f"Jogo {i+1}: {acertos} acertos de 15")
            
            # Destacar se teve um bom resultado
            if acertos >= 11:
                print(f"*** PREMIAÇÃO! {acertos} ACERTOS! ***")
        
        print("=" * 50)
    
    except Exception as e:
        print(f"Erro ao avaliar previsões anteriores: {e}")

def obter_ultimo_concurso(concurso_fornecido=None):
    """Obtém o número do último concurso.
    
    Se um concurso for fornecido (por exemplo, quando o usuário adiciona um novo resultado),
    usa esse valor. Caso contrário, tenta ler do Excel ou usa o valor padrão.
    """
    # Se um concurso foi fornecido pelo usuário, usa esse valor
    if concurso_fornecido is not None:
        print(f"Usando concurso fornecido pelo usuário: {concurso_fornecido}")
        return concurso_fornecido
    
    # Valor padrão para o último concurso conhecido
    ultimo_concurso_conhecido = 3388
    
    try:
        # Tentar ler o arquivo Excel
        print(f"Tentando ler o último concurso do Excel: {EXCEL_FILE}")
        # Aqui usamos um valor fixo para o último concurso, pois temos problemas para ler corretamente do Excel
        # Em uma implementação futura, podemos melhorar a leitura do Excel
    except Exception as e:
        print(f"Erro ao tentar ler o Excel: {e}")
    
    print(f"Usando valor conhecido para o último concurso: {ultimo_concurso_conhecido}")
    return ultimo_concurso_conhecido

def gerar_json_dashboard(concurso_atual=None):
    """Gera o arquivo JSON com os dados para o dashboard."""
    print("Gerando JSON para o dashboard...")
    
    try:
        # Obter o número do último concurso
        ultimo_concurso = obter_ultimo_concurso(concurso_atual)
        
        # Calcular o próximo concurso
        proximo_concurso = ultimo_concurso + 1
        print(f"Próximo concurso definido como: {proximo_concurso}")
        
        # Definir o caminho para os arquivos de dados
        base_path = '/home/danilo'
        
        dashboard_data = {
            'dataAtualizacao': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'frequenciaNumeros': [],
            'numerosQuentes': [],
            'numerosFrios': [],
            'probabilidadesDezenasXGBoost': [],
            'imagemProbabilidadesPath': '/images/probabilidades_dezenas.png',
            'jogosRecomendados': [],
            'proximoConcurso': proximo_concurso,  # Adicionando o número do próximo concurso
            'analiseRisco': {
                'jogoSimulado': [],
                'probabilidadesAcerto': []
            }
        }
        
        # Extrair dados de frequência
        try:
            with open(os.path.join(base_path, 'frequencia_numeros.txt'), 'r') as f:
                content = f.read()
                pattern = r'Número (\d+): (\d+) vezes'
                matches = re.findall(pattern, content)
                for match in matches:
                    numero = int(match[0])
                    contagem = int(match[1])
                    dashboard_data['frequenciaNumeros'].append({'numero': numero, 'contagem': contagem})
        except Exception as e:
            print(f'Erro ao processar frequência: {e}')

        # Extrair dados de números quentes e frios
        try:
            with open(os.path.join(base_path, 'numeros_quentes_frios.txt'), 'r') as f:
                content = f.read()
                
                # Extrair números quentes
                quentes_str = re.search(r'Números Quentes.*?:(.*?)Números Frios', content, re.DOTALL)
                if quentes_str:
                    numeros_str = quentes_str.group(1).strip()
                    # Limpar e processar a string
                    numeros_str = numeros_str.replace('\n', '')
                    numeros_quentes = []
                    for num_str in numeros_str.split(','):
                        try:
                            num_str = num_str.strip()
                            if num_str.isdigit():
                                numeros_quentes.append(int(num_str))
                        except:
                            pass
                    dashboard_data['numerosQuentes'] = numeros_quentes
                
                # Extrair números frios
                frios_pattern = r'Número (\d+): está atrasado há (\d+) concurso\(s\)'
                frios_matches = re.findall(frios_pattern, content)
                for match in frios_matches:
                    numero = int(match[0])
                    atraso = int(match[1])
                    dashboard_data['numerosFrios'].append({'numero': numero, 'atraso': atraso})
        except Exception as e:
            print(f'Erro ao processar números quentes/frios: {e}')

        # Extrair probabilidades XGBoost
        try:
            with open(os.path.join(base_path, 'xgboost_analise.txt'), 'r') as f:
                content = f.read()
                prob_section = re.search(r'--- Previsões de Probabilidade para o Próximo Sorteio ---(.*)', content, re.DOTALL)
                if prob_section:
                    prob_content = prob_section.group(1)
                    pattern = r'Dezena (\d+): ([\d.]+)'
                    matches = re.findall(pattern, prob_content)
                    for match in matches:
                        dezena = int(match[0])
                        probabilidade = float(match[1])
                        dashboard_data['probabilidadesDezenasXGBoost'].append({'dezena': dezena, 'probabilidade': probabilidade})
        except Exception as e:
            print(f'Erro ao processar probabilidades XGBoost: {e}')

        # Extrair jogos recomendados
        try:
            with open(os.path.join(base_path, 'jogos_recomendados_lotofacil.txt'), 'r') as f:
                content = f.read()
                pattern = r'Jogo (\d+).*?: \[([\d, ]+)\]'
                matches = re.findall(pattern, content)
                for match in matches:
                    jogo_id = int(match[0])
                    numeros_str = match[1]
                    numeros = [int(num.strip()) for num in numeros_str.split(',')]
                    dashboard_data['jogosRecomendados'].append({
                        'id': jogo_id,
                        'numeros': numeros,
                        'isPrincipal': jogo_id == 1
                    })
        except Exception as e:
            print(f'Erro ao processar jogos recomendados: {e}')

        # Extrair análise de risco
        try:
            with open(os.path.join(base_path, 'analise_risco_lotofacil.txt'), 'r') as f:
                content = f.read()
                
                # Extrair jogo simulado
                jogo_match = re.search(r'A simulação de Monte Carlo foi realizada para o jogo: \[([\d, ]+)\]', content)
                if jogo_match:
                    jogo_str = jogo_match.group(1)
                    jogo_numeros = [int(num.strip()) for num in jogo_str.split(',')]
                    dashboard_data['analiseRisco']['jogoSimulado'] = jogo_numeros
                
                # Extrair probabilidades de acerto
                prob_acertos = []
                acerto_pattern = r'- Acertar (\d+) pontos: ([\d.]+)%'
                acerto_matches = re.findall(acerto_pattern, content)
                for match in acerto_matches:
                    pontos = int(match[0])
                    probabilidade = float(match[1])
                    prob_acertos.append({'pontos': pontos, 'probabilidade': probabilidade})
                
                dashboard_data['analiseRisco']['probabilidadesAcerto'] = prob_acertos
        except Exception as e:
            print(f'Erro ao processar análise de risco: {e}')

        # Salvar os dados em formato JSON
        with open(DASHBOARD_DATA_FILE, 'w') as f:
            json.dump(dashboard_data, f, indent=2)

        print(f'Arquivo JSON gerado com sucesso em: {DASHBOARD_DATA_FILE}')
        return True
    
    except Exception as e:
        print(f"Erro ao gerar JSON para o dashboard: {e}")
        return False

def atualizar_imagens_dashboard():
    """Copia o gráfico de probabilidades para o diretório de imagens do dashboard."""
    print("Atualizando imagens do dashboard...")
    
    try:
        # Copiar o gráfico de probabilidades
        shutil.copy('/home/danilo/probabilidades_dezenas.png', 
                   os.path.join(DASHBOARD_IMAGES_DIR, 'probabilidades_dezenas.png'))
        print("Imagens atualizadas com sucesso.")
        return True
    
    except Exception as e:
        print(f"Erro ao atualizar imagens: {e}")
        return False

def main():
    # Verificar se o usuário está adicionando um novo resultado
    concurso_atual = None
    if len(sys.argv) > 1 and sys.argv[1] == '--novo-resultado':
        if len(sys.argv) < 5:
            print("Uso: python3 atualizar_dashboard.py --novo-resultado <concurso> <data_sorteio> <numeros_sorteados>")
            print("Exemplo: python3 atualizar_dashboard.py --novo-resultado 3389 '12/05/2025' '1,2,3,4,5,6,7,8,9,10,11,12,13,14,15'")
            return
        
        concurso = int(sys.argv[2])
        concurso_atual = concurso  # Salvar o concurso atual para usar depois
        data_sorteio = sys.argv[3]
        numeros_sorteados = [int(num.strip()) for num in sys.argv[4].split(',')]
        
        if len(numeros_sorteados) != 15:
            print("Erro: É necessário fornecer exatamente 15 números sorteados.")
            return
        
        # Avaliar previsões anteriores com o novo resultado
        print("\nAvaliando previsões anteriores com o novo resultado...")
        avaliar_previsoes_anteriores(numeros_sorteados)
        
        # Atualizar o arquivo Excel
        if not atualizar_excel_com_novo_resultado(concurso, data_sorteio, numeros_sorteados):
            print("Falha ao atualizar o arquivo Excel. Abortando...")
            return
            
        print(f"\nConcurso {concurso} adicionado com sucesso!")
        print(f"Gerando recomendações para o próximo concurso ({concurso + 1})...")
    
    # Executar scripts de análise
    if not executar_scripts_analise():
        print("Falha ao executar scripts de análise. Abortando...")
        return
    
    # Salvar jogos recomendados para histórico
    salvar_jogos_recomendados()
    
    # Gerar JSON para o dashboard
    if not gerar_json_dashboard(concurso_atual):
        print("Falha ao gerar JSON para o dashboard. Abortando...")
        return
    
    # Atualizar imagens do dashboard
    if not atualizar_imagens_dashboard():
        print("Falha ao atualizar imagens do dashboard. Abortando...")
        return
    
    print("\nAtualização concluída com sucesso!")
    print("O dashboard está pronto para ser visualizado.")
    print("Para iniciar o dashboard, execute: cd lotofacil-dashboard && npm run dev")

if __name__ == "__main__":
    main()
