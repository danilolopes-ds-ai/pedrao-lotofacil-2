#!/usr/bin/env python3
import re

xgboost_results_path = "/home/danilo/xgboost_analise.txt"
backtesting_summary_path = "/home/danilo/backtesting_summary.txt"

def summarize_backtesting_results():
    results = []
    logloss_values = []
    accuracy_values = []

    try:
        with open(xgboost_results_path, "r") as f:
            content = f.readlines()

        results.append("Resumo da Validação do Modelo XGBoost com Backtesting:\n")
        results.append("--------------------------------------------------------\n")
        results.append("O backtesting foi realizado utilizando os últimos 20% dos dados históricos como conjunto de teste para cada um dos 25 modelos (um para cada dezena). As métricas de LogLoss e Acurácia foram calculadas para cada modelo nesse conjunto de teste.\n")

        for line in content:
            match = re.search(r"Dezena (\d+): Modelo XGBoost treinado. LogLoss no teste: ([\d.]+), Acurácia no teste: ([\d.]+)", line)
            if match:
                dezena = int(match.group(1))
                logloss = float(match.group(2))
                accuracy = float(match.group(3))
                results.append(f"- Dezena {dezena:02d}: LogLoss = {logloss:.4f}, Acurácia = {accuracy:.4f}")
                logloss_values.append(logloss)
                accuracy_values.append(accuracy)
        
        if logloss_values and accuracy_values:
            avg_logloss = sum(logloss_values) / len(logloss_values)
            avg_accuracy = sum(accuracy_values) / len(accuracy_values)
            min_accuracy = min(accuracy_values)
            max_accuracy = max(accuracy_values)
            results.append("\nResumo Geral das Métricas de Validação (Backtesting):")
            results.append(f"- LogLoss Médio: {avg_logloss:.4f}")
            results.append(f"- Acurácia Média: {avg_accuracy:.4f}")
            results.append(f"- Acurácia Mínima: {min_accuracy:.4f}")
            results.append(f"- Acurácia Máxima: {max_accuracy:.4f}")
        else:
            results.append("\nNenhum resultado de validação encontrado no arquivo de análise do XGBoost.")
        
        results.append("\nConsiderações sobre a Validação:")
        results.append("A acurácia, especialmente em problemas com classes desbalanceadas (um número ser sorteado ou não), pode não ser a métrica ideal isoladamente. O LogLoss fornece uma medida da incerteza das previsões.")
        results.append("É crucial lembrar que a natureza dos jogos de loteria é predominantemente aleatória. Modelos preditivos, mesmo com backtesting, têm limitações significativas e não garantem acertos futuros. Os resultados devem ser interpretados com cautela.")

        with open(backtesting_summary_path, "w") as f_out:
            for line in results:
                f_out.write(line + "\n")
        
        return f"Resumo do backtesting salvo em: {backtesting_summary_path}"

    except FileNotFoundError:
        return f"Erro: Arquivo {xgboost_results_path} não encontrado."
    except Exception as e:
        return f"Erro ao processar o resumo do backtesting: {e}"

if __name__ == "__main__":
    summary_message = summarize_backtesting_results()
    print(summary_message)
    if "salvo em" in summary_message:
        with open(backtesting_summary_path, "r") as f_read:
            print("\nConteúdo do Resumo do Backtesting:")
            print(f_read.read())

