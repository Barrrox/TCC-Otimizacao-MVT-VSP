import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sys
sys.path.append("src")
from PARAMETROS import LINHAS_ALVO

INPUT_DIR = "data/03_processed"
OUTPUT_DIR = "output/carga_maxima"
TIPOS_DIA = ["util", "sabado", "domingo"]

def plot_scatter(linha, tipo_dia):
    file_path = os.path.join(INPUT_DIR, linha, f"{tipo_dia}_viagens.csv")
    if not os.path.exists(file_path):
        return

    df = pd.read_csv(file_path, sep=";")
    if df.empty:
        return
        
    df["SAIDA"] = pd.to_datetime(df["SAIDA"], errors="coerce")
    
    # Agrupa por viagem (SAIDA identifica a viagem MCO unicamente no df gerado)
    df_max = df.groupby(["SAIDA", "SENTIDO"])["Carga_Veiculo"].max().reset_index()
    df_max["Hora"] = df_max["SAIDA"].dt.hour + (df_max["SAIDA"].dt.minute / 60.0)

    plt.figure(figsize=(10, 5))
    sns.scatterplot(data=df_max, x="Hora", y="Carga_Veiculo", hue="SENTIDO", alpha=0.6)
    
    # Linha de alerta de lotação irreal (> 150)
    plt.axhline(150, color='red', linestyle='--', label="Limite Crítico (150 pass)")
    
    plt.title(f"Carga Máxima por Viagem - {linha} ({tipo_dia.upper()})")
    plt.xlabel("Hora do Dia (Decimal)")
    plt.ylabel("Carga Máxima (Passageiros)")
    plt.xlim(0, 24)
    plt.grid(True, alpha=0.3)
    plt.legend()
    
    out_path = os.path.join(OUTPUT_DIR, linha)
    os.makedirs(out_path, exist_ok=True)
    plt.savefig(os.path.join(out_path, f"{tipo_dia}.png"), bbox_inches="tight")
    plt.close()

if __name__ == "__main__":
    for l in LINHAS_ALVO:
        for t in TIPOS_DIA:
            plot_scatter(l, t)
    print("Graficos de scatter gerados.")
