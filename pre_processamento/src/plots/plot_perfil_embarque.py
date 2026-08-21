import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sys
sys.path.append("src")
from PARAMETROS import LINHAS_ALVO, CAMINHOS

INPUT_DIR = CAMINHOS.DIR_EMBARQUES_RATEADOS
OUTPUT_DIR = "output/perfil_embarque"
TIPOS_DIA = ["util", "sabado", "domingo"]

def plot_perfil(linha, tipo_dia):
    file_path = os.path.join(INPUT_DIR, linha, f"{tipo_dia}.csv")
    if not os.path.exists(file_path):
        return

    df = pd.read_csv(file_path, sep=";")
    if df.empty:
        return
        
    # Criar Sequência Contínua (Ciclo)
    max_ida = df[df["SENTIDO"] == "Ida"]["Sequencia_PED"].max() if "Ida" in df["SENTIDO"].values else 0
    
    def calc_seq_ciclo(row):
        if row["SENTIDO"] == "Ida":
            return row["Sequencia_PED"]
        return row["Sequencia_PED"] + max_ida

    df["Seq_Ciclo"] = df.apply(calc_seq_ciclo, axis=1)
        
    # Agrupar media de embarque
    df_agg = df.groupby(["Seq_Ciclo", "SENTIDO"])["Embarques_Rateados"].mean().reset_index()

    plt.figure(figsize=(12, 6))
    sns.lineplot(data=df_agg, x="Seq_Ciclo", y="Embarques_Rateados", hue="SENTIDO", marker="o", linewidth=2)
    
    # Marcar apenas o PC2 (ponto de virada entre Ida e Volta)
    if max_ida > 0 and max_ida < df["Seq_Ciclo"].max():
        pc2_mark = max_ida + 0.5
        plt.axvline(x=pc2_mark, color='red', linestyle='--', alpha=0.6)
        plt.text(pc2_mark, df_agg["Embarques_Rateados"].max() * 0.95, ' PC2', color='red', rotation=90, verticalalignment='top')
    
    plt.title(f"Perfil de Embarque Médio Contínuo (Ida + Volta) - {linha} ({tipo_dia.upper()})")
    plt.xlabel("Sequência Contínua do PED (Ciclo)")
    plt.ylabel("Embarque Médio (Passageiros)")
    plt.grid(True, alpha=0.3)
    
    out_path = os.path.join(OUTPUT_DIR, linha)
    os.makedirs(out_path, exist_ok=True)
    plt.savefig(os.path.join(out_path, f"{tipo_dia}.png"), bbox_inches="tight")
    plt.close()

if __name__ == "__main__":
    for l in LINHAS_ALVO:
        for t in TIPOS_DIA:
            plot_perfil(l, t)
    print("Graficos de perfil contínuo gerados.")
