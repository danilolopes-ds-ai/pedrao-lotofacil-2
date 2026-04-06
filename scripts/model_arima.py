import pandas as pd
from collections import Counter
from statsmodels.tsa.arima.model import ARIMA
import warnings

# Suppress warnings from statsmodels
warnings.filterwarnings("ignore")

# Caminho do arquivo Excel
excel_file_path = "/home/danilo/Documentos/lotofacil_solucao_preditiva/dados_entrada/Lotofaciloficial.xlsx"
output_arima_path = "/home/danilo/arima_tendencias.txt"

def modelar_series_temporais():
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

        df_valid_concursos = df[pd.to_numeric(df["Concurso"], errors="coerce").notna()].copy()
        if "Concurso" in df_valid_concursos.columns:
            df_valid_concursos.loc[:, "Concurso"] = df_valid_concursos["Concurso"].astype(int)
            df_valid_concursos.sort_values(by="Concurso", inplace=True) # Ordenar por concurso para séries temporais
        else: # Se não há coluna concurso, assume que já está em ordem
            pass 

        for col in dezena_cols:
            df_valid_concursos.loc[:, col] = pd.to_numeric(df_valid_concursos[col], errors="coerce")

        resultados_arima = []
        resultados_arima.append("Modelagem de Tendências com ARIMA para cada Dezena da Lotofácil:\n")
        resultados_arima.append("Nota: A aplicação de ARIMA a dados de loteria, que são inerentemente aleatórios, pode não produzir previsões confiáveis. Os resultados abaixo demonstram a aplicação técnica do modelo.\n")

        for numero in range(1, 26):
            # Criar a série temporal para o número: 1 se sorteado, 0 caso contrário
            serie_numero = df_valid_concursos[dezena_cols].apply(lambda row: 1 if numero in row.values else 0, axis=1)
            
            if len(serie_numero) < 20: # Checagem mínima de pontos para ARIMA
                resultados_arima.append(f"Dezena {numero:02d}: Dados insuficientes para modelagem ARIMA ({len(serie_numero)} pontos).")
                continue
            
            try:
                # Tentar um modelo ARIMA simples (p,d,q). Ex: (1,1,1) ou (5,1,0)
                # Achar ordens ótimas (p,d,q) para cada série é complexo e demorado.
                # Usaremos uma ordem comum como (1,1,1) para demonstração.
                # Para dados binários, ARIMA pode não ser o ideal, mas é o solicitado.
                model = ARIMA(serie_numero.astype(float), order=(1, 1, 1))
                model_fit = model.fit()
                
                # Prever o próximo valor
                forecast = model_fit.forecast(steps=1)
                forecast_value = forecast.iloc[0]
                
                resultados_arima.append(f"Dezena {numero:02d}: Modelo ARIMA(1,1,1) ajustado. Previsão para o próximo concurso: {forecast_value:.4f} (Interpretar como propensão, não probabilidade direta).")
            except Exception as e:
                resultados_arima.append(f"Dezena {numero:02d}: Falha ao ajustar modelo ARIMA(1,1,1). Erro: {str(e)}")

        with open(output_arima_path, "w") as f:
            for line in resultados_arima:
                f.write(line + "\n")
        
        return f"Modelagem ARIMA concluída e resultados salvos em: {output_arima_path}"

    except FileNotFoundError:
        return f"Erro: Arquivo \'{excel_file_path}\' não encontrado."
    except Exception as e:
        return f"Erro ao processar o arquivo Excel para modelagem ARIMA: {e}"

if __name__ == "__main__":
    resultado = modelar_series_temporais()
    print(resultado)
    if "salvos em" in resultado:
        with open(output_arima_path, "r") as f_read:
            print("\nConteúdo do arquivo ARIMA:")
            print(f_read.read())

