#!/usr/bin/env python3
import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, log_loss
from collections import Counter
import warnings

warnings.filterwarnings("ignore")

excel_file_path = "/home/danilo/Documentos/lotofacil_solucao_preditiva/dados_entrada/Lotofaciloficial.xlsx"
output_xgboost_analysis_path = "/home/danilo/xgboost_analise.txt"
output_model_path_prefix = "/home/danilo/xgboost_model_num_"

def carregar_e_preparar_dados():
    df = pd.read_excel(excel_file_path, sheet_name=0, skiprows=6, header=None)
    if len(df.columns) >= 17:
        df.columns = ["Concurso", "Data Sorteio"] + [f"Bola_{i}" for i in range(1, 16)] + [f"Extra_{i}" for i in range(1, len(df.columns) - 16)]
        dezena_cols = [f"Bola_{i}" for i in range(1, 16)]
    elif len(df.columns) == 15:
        df.columns = [f"Bola_{i}" for i in range(1, 16)] # Sem concurso e data
        # Adicionar coluna de concurso fictícia para ordenação e processamento
        df.insert(0, 'Concurso', range(1, len(df) + 1))
        df.insert(1, 'Data Sorteio', pd.NaT) # Adicionar coluna de data fictícia
        dezena_cols = df.columns[2:].tolist() # Bolas são da 3a coluna em diante
    else:
        raise ValueError(f"Número de colunas ({len(df.columns)}) não é suficiente.")

    df = df[pd.to_numeric(df["Concurso"], errors="coerce").notna()].copy()
    df["Concurso"] = df["Concurso"].astype(int)
    df.sort_values(by="Concurso", inplace=True)

    for col in dezena_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    
    # Extrair todas as dezenas sorteadas para cada concurso
    df["sorteados"] = df[dezena_cols].apply(lambda row: set(row.dropna().astype(int)), axis=1)
    return df, dezena_cols

def criar_features(df, numero_alvo, historico_max_atraso=50):
    features_list = []
    targets = []

    # Frequencia acumulada e atraso
    frequencia_acumulada = Counter()
    ultimo_sorteio_visto = {num: 0 for num in range(1, 26)}

    for index, row in df.iterrows():
        concurso_atual = row["Concurso"]
        sorteados_neste_concurso = row["sorteados"]

        if concurso_atual <= historico_max_atraso: # Pular os primeiros para ter histórico suficiente
            # Atualizar contadores para o próximo passo
            for num_sorteado in sorteados_neste_concurso:
                frequencia_acumulada[num_sorteado] += 1
                ultimo_sorteio_visto[num_sorteado] = concurso_atual
            continue

        # Features para o número alvo com base no histórico *antes* deste concurso
        freq_num_alvo = frequencia_acumulada.get(numero_alvo, 0)
        atraso_num_alvo = concurso_atual - 1 - ultimo_sorteio_visto.get(numero_alvo, 0)
        
        # Features dos últimos N sorteios (ex: últimos 5)
        features_ultimos_sorteios = {}
        for i in range(1, 6):
            sorteio_anterior = df[df["Concurso"] == concurso_atual - i]
            if not sorteio_anterior.empty:
                features_ultimos_sorteios[f"num_alvo_saiu_T-{i}"] = 1 if numero_alvo in sorteio_anterior.iloc[0]["sorteados"] else 0
            else:
                features_ultimos_sorteios[f"num_alvo_saiu_T-{i}"] = 0 # Ou NaN, ou pular este registro
        
        # Outras features (ex: contagem de pares/ímpares no sorteio anterior)
        sorteio_t_menos_1 = df[df["Concurso"] == concurso_atual - 1]
        pares_t_menos_1 = 0
        impares_t_menos_1 = 0
        if not sorteio_t_menos_1.empty:
            dezenas_t_menos_1 = sorteio_t_menos_1.iloc[0]["sorteados"]
            for dezena in dezenas_t_menos_1:
                if dezena % 2 == 0: pares_t_menos_1 += 1
                else: impares_t_menos_1 += 1
        
        current_features = {
            "freq_num_alvo": freq_num_alvo,
            "atraso_num_alvo": atraso_num_alvo,
            "pares_sorteio_anterior": pares_t_menos_1,
            "impares_sorteio_anterior": impares_t_menos_1,
            **features_ultimos_sorteios
        }
        features_list.append(current_features)
        targets.append(1 if numero_alvo in sorteados_neste_concurso else 0)

        # Atualizar contadores para o próximo passo (após usar o histórico até t-1)
        for num_sorteado in sorteados_neste_concurso:
            frequencia_acumulada[num_sorteado] += 1
            ultimo_sorteio_visto[num_sorteado] = concurso_atual
            
    return pd.DataFrame(features_list), pd.Series(targets)

def aplicar_xgboost():
    df, dezena_cols = carregar_e_preparar_dados()
    resultados_finais = ["Análise e Previsão com XGBoost para Lotofácil:\n"]
    
    # Guardar previsões para o próximo sorteio (após o último do histórico)
    previsoes_proximo_sorteio = {}

    for num_alvo in range(1, 26):
        resultados_finais.append(f"\n--- Processando Dezena {num_alvo:02d} ---")
        X, y = criar_features(df, num_alvo)

        if X.empty or len(X) < 20: # Checagem mínima de dados
            resultados_finais.append(f"Dezena {num_alvo:02d}: Dados insuficientes para modelagem ({len(X)} amostras).")
            previsoes_proximo_sorteio[num_alvo] = 0 # Sem previsão
            continue

        # Dividir em treino e teste (últimos 20% para teste - backtesting)
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)

        if X_train.empty or X_test.empty:
            resultados_finais.append(f"Dezena {num_alvo:02d}: Dados insuficientes após divisão treino/teste.")
            previsoes_proximo_sorteio[num_alvo] = 0
            continue
            
        model = xgb.XGBClassifier(objective='binary:logistic', eval_metric='logloss', use_label_encoder=False, random_state=42)
        try:
            model.fit(X_train, y_train)
            # Salvar modelo
            # model.save_model(f"{output_model_path_prefix}{num_alvo:02d}.json")

            y_pred_proba = model.predict_proba(X_test)[:, 1]
            logloss = log_loss(y_test, y_pred_proba)
            # Accuracy não é ideal para classes desbalanceadas, mas para referência
            y_pred_class = model.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred_class)
            resultados_finais.append(f"Dezena {num_alvo:02d}: Modelo XGBoost treinado. LogLoss no teste: {logloss:.4f}, Acurácia no teste: {accuracy:.4f}")

            # Preparar features para prever o próximo sorteio (após o último concurso no df)
            frequencia_total_num_alvo = df["sorteados"].apply(lambda s: num_alvo in s).sum()
            ultimo_concurso_num_alvo_saiu = df[df["sorteados"].apply(lambda s: num_alvo in s)]["Concurso"].max()
            if pd.isna(ultimo_concurso_num_alvo_saiu):
                 ultimo_concurso_num_alvo_saiu = 0
            
            proximo_concurso_num = df["Concurso"].max() + 1
            atraso_para_proximo = proximo_concurso_num - 1 - ultimo_concurso_num_alvo_saiu

            features_ultimos_para_proximo = {}
            for i in range(1, 6):
                sorteio_ref = df[df["Concurso"] == df["Concurso"].max() - (i-1)] # T, T-1, ..., T-4
                if not sorteio_ref.empty:
                    features_ultimos_para_proximo[f"num_alvo_saiu_T-{i}"] = 1 if num_alvo in sorteio_ref.iloc[0]["sorteados"] else 0
                else:
                    features_ultimos_para_proximo[f"num_alvo_saiu_T-{i}"] = 0
            
            ultimo_sorteio_registrado = df[df["Concurso"] == df["Concurso"].max()]
            pares_ultimo_registrado = 0
            impares_ultimo_registrado = 0
            if not ultimo_sorteio_registrado.empty:
                dezenas_ultimo_registrado = ultimo_sorteio_registrado.iloc[0]["sorteados"]
                for dezena in dezenas_ultimo_registrado:
                    if dezena % 2 == 0: pares_ultimo_registrado +=1
                    else: impares_ultimo_registrado +=1

            features_para_previsao = pd.DataFrame([{
                "freq_num_alvo": frequencia_total_num_alvo, # Frequência total como proxy
                "atraso_num_alvo": atraso_para_proximo,
                "pares_sorteio_anterior": pares_ultimo_registrado,
                "impares_sorteio_anterior": impares_ultimo_registrado,
                **features_ultimos_para_proximo
            }])
            # Garantir a ordem das colunas igual ao treino
            features_para_previsao = features_para_previsao[X_train.columns]

            prob_proximo_sorteio = model.predict_proba(features_para_previsao)[0, 1]
            previsoes_proximo_sorteio[num_alvo] = prob_proximo_sorteio
            resultados_finais.append(f"Dezena {num_alvo:02d}: Probabilidade prevista para o próximo sorteio: {prob_proximo_sorteio:.4f}")

        except Exception as e:
            resultados_finais.append(f"Dezena {num_alvo:02d}: Falha no XGBoost. Erro: {str(e)}")
            previsoes_proximo_sorteio[num_alvo] = 0

    resultados_finais.append("\n--- Previsões de Probabilidade para o Próximo Sorteio ---")
    # Ordenar por probabilidade descendente
    previsoes_ordenadas = sorted(previsoes_proximo_sorteio.items(), key=lambda item: item[1], reverse=True)
    for num, prob in previsoes_ordenadas:
        resultados_finais.append(f"Dezena {num:02d}: {prob:.4f}")

    with open(output_xgboost_analysis_path, "w") as f:
        for line in resultados_finais:
            f.write(line + "\n")
    
    return f"Análise XGBoost concluída. Resultados em {output_xgboost_analysis_path}", previsoes_proximo_sorteio

if __name__ == "__main__":
    resultado_msg, _ = aplicar_xgboost()
    print(resultado_msg)
    # Para ver o conteúdo do arquivo:
    # with open(output_xgboost_analysis_path, "r") as f_read:
    # print("\nConteúdo do arquivo XGBoost:")
    # print(f_read.read())

