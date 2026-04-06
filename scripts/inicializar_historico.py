#!/usr/bin/env python3
import pickle
import os
import json

# Configurações de caminhos
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(BASE_DIR)
PERFORMANCE_FILE = os.path.join(PARENT_DIR, 'historico_desempenho.pkl')

def inicializar_historico_desempenho():
    """Inicializa o histórico de desempenho com os resultados do concurso 3388."""
    
    # Números sorteados no concurso 3388
    numeros_3388 = [2, 3, 4, 5, 8, 12, 14, 16, 17, 18, 19, 21, 22, 25]
    
    # Jogos recomendados pelo XGBoost para o concurso 3388
    jogos_xgboost = [
        [2, 3, 5, 7, 10, 11, 12, 13, 15, 16, 17, 18, 19, 21, 24],
        [2, 3, 5, 7, 8, 10, 11, 13, 15, 17, 18, 19, 20, 22, 24],
        [2, 3, 4, 5, 7, 10, 11, 12, 13, 15, 16, 17, 18, 21, 24],
        [1, 2, 3, 5, 7, 10, 11, 12, 13, 15, 17, 18, 19, 22, 24],
        [2, 3, 4, 7, 10, 11, 12, 13, 15, 16, 17, 18, 19, 21, 24]
    ]
    
    # Calcular acertos para cada jogo
    acertos_xgboost = []
    for jogo in jogos_xgboost:
        acertos = sum(1 for num in jogo if num in numeros_3388)
        acertos_xgboost.append(acertos)
    
    # Calcular prêmios (valores aproximados)
    premios_xgboost = 0.0
    for acertos in acertos_xgboost:
        if acertos == 11:
            premios_xgboost += 6.0
        elif acertos == 12:
            premios_xgboost += 12.0
        elif acertos == 13:
            premios_xgboost += 25.0
        elif acertos == 14:
            premios_xgboost += 1500.0
        elif acertos == 15:
            premios_xgboost += 1500000.0
    
    # Criar histórico de desempenho
    historico = {
        'xgboost': {
            'acertos': acertos_xgboost,
            'total_jogos': len(jogos_xgboost),
            'premios': premios_xgboost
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
        'ultimo_concurso_avaliado': 3388
    }
    
    # Salvar histórico
    with open(PERFORMANCE_FILE, 'wb') as f:
        pickle.dump(historico, f)
    
    print("Histórico de desempenho inicializado com os resultados do concurso 3388:")
    print(f"Números sorteados: {numeros_3388}")
    print("\nDesempenho XGBoost:")
    for i, (jogo, acertos) in enumerate(zip(jogos_xgboost, acertos_xgboost)):
        premio = 0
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
        
        print(f"Jogo {i+1}: {jogo} - {acertos} acertos - Prêmio: R$ {premio:.2f}")
    
    print(f"\nTotal de jogos: {len(jogos_xgboost)}")
    print(f"Média de acertos: {sum(acertos_xgboost) / len(acertos_xgboost):.2f}")
    print(f"Prêmios acumulados: R$ {premios_xgboost:.2f}")
    
    # Calcular pesos adaptativos com base no desempenho
    if premios_xgboost == 0:
        # Se o XGBoost não ganhou nada, aumentar o peso da abordagem híbrida
        print("\nComo a abordagem XGBoost não ganhou nada no concurso 3388, os pesos serão ajustados:")
        historico['pesos']['xgboost'] = 0.4
        historico['pesos']['repeticao'] = 0.4
        historico['pesos']['atraso'] = 0.2
        
        # Salvar histórico atualizado
        with open(PERFORMANCE_FILE, 'wb') as f:
            pickle.dump(historico, f)
        
        print(f"- XGBoost: {historico['pesos']['xgboost']:.2f}")
        print(f"- Repetição: {historico['pesos']['repeticao']:.2f}")
        print(f"- Atraso: {historico['pesos']['atraso']:.2f}")
    
    print("\nHistórico salvo em:", PERFORMANCE_FILE)

if __name__ == "__main__":
    inicializar_historico_desempenho()
