import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sys
sys.path.append("src")
from PARAMETROS import LINHAS_ALVO, CAMINHOS

INPUT_DIR = CAMINHOS.DIR_EMBARQUES_RATEADOS
OUTPUT_DIR = "output/heatmap_embarque"
TIPOS_DIA = ["util", "sabado", "domingo"]

def plot_heatmap(linha, tipo_dia):
    file_path = os.path.join(INPUT_DIR, linha, f"{tipo_dia}.csv")
    if not os.path.exists(file_path):
        return

    df = pd.read_csv(file_path, sep=";")
    if df.empty:
        return
        
    df["SAIDA"] = pd.to_datetime(df["SAIDA"], errors="coerce")
    df["Hora"] = df["SAIDA"].dt.hour
    
    # Criar Sequência Contínua (Ciclo)
    max_ida = df[df["SENTIDO"] == "Ida"]["Sequencia_PED"].max() if "Ida" in df["SENTIDO"].values else 0
    
    def calc_seq_ciclo(row):
        if row["SENTIDO"] == "Ida":
            return row["Sequencia_PED"]
        return row["Sequencia_PED"] + max_ida

    df["Seq_Ciclo"] = df.apply(calc_seq_ciclo, axis=1)
    
    # Agora gera um único Heatmap consolidado (Ida + Volta)
    pivot = df.pivot_table(index="Seq_Ciclo", columns="Hora", values="Embarques_Rateados", aggfunc="mean").fillna(0)
    
    plt.figure(figsize=(14, 8))
    ax = sns.heatmap(pivot, cmap="YlOrRd", cbar_kws={'label': 'Embarque Médio'})
    
    # Marcar apenas o PC2 no eixo Y (ponto de virada entre Ida e Volta)
    if max_ida > 0 and max_ida < df["Seq_Ciclo"].max():
        # Encontra as posições no eixo Y para desenhar a linha entre o fim da Ida e o inicio da Volta
        if max_ida in pivot.index:
            y_pos = list(pivot.index).index(max_ida) + 1 # Linha logo após o último PED da Ida
            ax.axhline(y_pos, color='blue', linestyle='--', alpha=0.8, linewidth=2)
            ax.text(pivot.shape[1], y_pos, ' PC2', color='blue', verticalalignment='center')

    plt.title(f"Heatmap Espaço-Tempo Contínuo (Ciclo) - {linha} ({tipo_dia.upper()})")
    plt.xlabel("Hora do Dia")
    plt.ylabel("Sequência Contínua do PED (Ciclo)")
    
    out_path = os.path.join(OUTPUT_DIR, linha)
    os.makedirs(out_path, exist_ok=True)
    # Remove a separação por sentido no nome do arquivo
    plt.savefig(os.path.join(out_path, f"{tipo_dia}_ciclo.png"), bbox_inches="tight")
    plt.close()

if __name__ == "__main__":
    for l in LINHAS_ALVO:
        for t in TIPOS_DIA:
            plot_heatmap(l, t)
    print("Graficos heatmap ciclo continuo gerados.")
