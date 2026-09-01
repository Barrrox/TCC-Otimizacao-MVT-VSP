import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sys
sys.path.append("src")
from PARAMETROS import LINHAS_ALVO, CAMINHOS

INPUT_DIR = CAMINHOS.DIR_HEADWAYS
OUTPUT_DIR = "output/headways"
TIPOS_DIA = ["util"] # Headways apenas para dias úteis (ADR 0015)

def plot_headways(linha, tipo_dia):
    file_path = os.path.join(INPUT_DIR, f"{linha}.csv")
    if not os.path.exists(file_path):
        return

    df = pd.read_csv(file_path, sep=";")
    if df.empty:
        return
        
    # Converter minutos totais para hora fracionária para o eixo X
    df["Hora_Saida"] = df["Saida_PC1_Min"] / 60.0
    
    # Converter headway para minutos apenas para visualização
    df["Headway_Min_Plot"] = df["Headway_Seg"] / 60.0

    plt.figure(figsize=(10, 5))
    sns.lineplot(data=df, x="Hora_Saida", y="Headway_Min_Plot", marker="o", linewidth=2, color="teal")
    
    # Marcar média
    media = df["Headway_Min_Plot"].mean()
    plt.axhline(media, color='red', linestyle='--', alpha=0.6, label=f"Média: {media:.1f} min")
    
    plt.title(f"Variação de Headway - {linha} ({tipo_dia.upper()})")
    plt.xlabel("Hora do Dia (Partida PC1)")
    plt.ylabel("Headway (Minutos)")
    
    # Garantir escala X até 24h
    max_h = df["Hora_Saida"].max()
    plt.xlim(4, max(24, max_h + 1)) 
    
    plt.grid(True, alpha=0.3)
    plt.legend()
    
    out_path = os.path.join(OUTPUT_DIR, linha)
    os.makedirs(out_path, exist_ok=True)
    plt.savefig(os.path.join(out_path, f"{tipo_dia}.png"), bbox_inches="tight")
    plt.close()

if __name__ == "__main__":
    for l in LINHAS_ALVO:
        for t in TIPOS_DIA:
            plot_headways(l, t)
    print("Gráficos de headways gerados em output/headways.")
