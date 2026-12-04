import os
import sys
import numpy as np
import pandas as pd
import plotly.graph_objects as go

# Setup paths
_DIR = os.path.dirname(os.path.abspath(__file__))
_DASHBOARD_DIR = os.path.dirname(_DIR)
_IMPL_DIR = os.path.dirname(_DASHBOARD_DIR)
sys.path.insert(0, _IMPL_DIR)

from dashboard.trace_engine import (
    listar_runs, carregar_raw_data, resumo_ciclos, COR_TIPO
)

# Cores adaptadas para o modo claro (Acadêmico)
CORES_ACADEMICAS = {
    "Mini": "#81c784",          # Verde claro
    "Convencional": "#42a5f5",  # Azul
    "Padron": "#ffb74d",        # Laranja
    "Articulado": "#ab47bc"     # Roxo
}

def _calcular_knee_point(F):
    ideal = F.min(axis=0)
    nadir = F.max(axis=0)
    denom = nadir - ideal
    denom[denom == 0] = 1e-9
    F_norm = (F - ideal) / denom
    p1 = np.array([0.0, 0.0])
    p2 = np.array([1.0, 1.0])
    distancias = []
    for p0 in F_norm:
        dist = np.abs((p2[0]-p1[0])*(p1[1]-p0[1]) - (p1[0]-p0[0])*(p2[1]-p1[1])) / np.linalg.norm(p2 - p1)
        distancias.append(dist)
    return np.argmax(distancias)

def gerar_figura_academica(df_resumo, linha_id):
    # Eixo X apenas com a hora
    ciclos_x = [str(r['hora_saida_str']) for _, r in df_resumo.iterrows()]
    
    capacidades = df_resumo["capacidade"].tolist()
    lotacoes = df_resumo["lot_nominal_max"].tolist()
    
    fig = go.Figure()

    # Trace 1: Capacidade (Fundo Cinza)
    fig.add_trace(go.Bar(
        x=ciclos_x,
        y=capacidades,
        name="Capacidade Livre",
        marker_color="#f5f5f5",
        marker_line=dict(color="#bdbdbd", width=1),
        hoverinfo="skip"
    ))

    # Preparar dados para o Trace 2 (Lotação contida na capacidade) e Trace 3 (Excesso)
    capped_load = []
    excesso = []
    cores_barras = []
    
    for i, row in df_resumo.iterrows():
        lot = lotacoes[i]
        cap = capacidades[i]
        tipo = row["tipo_label"]
        cores_barras.append(CORES_ACADEMICAS.get(tipo, "#9e9e9e"))
        
        if lot <= cap:
            capped_load.append(lot)
            excesso.append(0)
        else:
            capped_load.append(cap)
            excesso.append(lot - cap)

    # Trace 2: Lotação Acomodada
    fig.add_trace(go.Bar(
        x=ciclos_x,
        y=capped_load,
        name="Lotação",
        marker=dict(color=cores_barras, line=dict(color="#424242", width=0.5)),
        showlegend=False
    ))

    # Trace 3: Excesso (Vermelho Sólido)
    if any(v > 0 for v in excesso):
        x_exc = [x for x, exc in zip(ciclos_x, excesso) if exc > 0]
        y_exc = [exc for exc in excesso if exc > 0]
        base_exc = [cap for cap, exc in zip(capacidades, excesso) if exc > 0]
        
        fig.add_trace(go.Bar(
            x=x_exc,
            y=y_exc,
            base=base_exc,
            name="Superlotação",
            marker_color="#d32f2f", # Vermelho forte acadêmico
            marker_line=dict(color="#b71c1c", width=1)
        ))

    # Adicionar legenda "Fake" para os tipos de onibus
    for tipo, cor in CORES_ACADEMICAS.items():
        if tipo in df_resumo["tipo_label"].values:
            fig.add_trace(go.Bar(
                x=[None], y=[None],
                name=f"Frota: {tipo}",
                marker_color=cor,
                marker_line=dict(color="#424242", width=0.5)
            ))

    # Layout Acadêmico
    fig.update_layout(
        title=dict(text=f"Análise de Lotação vs Capacidade — Ponto Médio (Linha {linha_id})", font=dict(color="black", size=16)),
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(color="black", family="Arial"),
        barmode="overlay", # Overlay permite que Trace 2 cubra o fundo Trace 1
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5,
            bordercolor="#e0e0e0", borderwidth=1, bgcolor="white"
        ),
        margin=dict(l=50, r=20, t=80, b=50),
        width=1200,
        height=500
    )
    
    # Ocultar ticks em excesso no eixo X para ficar limpo
    tickvals = list(range(0, len(ciclos_x), max(1, len(ciclos_x)//15)))
    ticktext = [ciclos_x[i] for i in tickvals]
    
    fig.update_xaxes(
        title="Horário de Partida (Ciclo)", 
        gridcolor="#eeeeee", 
        linecolor="#9e9e9e",
        tickvals=tickvals,
        ticktext=ticktext,
        tickangle=0
    )
    
    fig.update_yaxes(
        title="Número de Passageiros", 
        gridcolor="#eeeeee", 
        linecolor="#9e9e9e"
    )
    
    return fig

def main():
    runs = listar_runs()
    if not runs:
        print("Nenhuma run encontrada.")
        return
    run_recente = runs[0]
    linhas = ["4802A_05", "638_01", "3030_01", "8350_02"]
    
    for linha in linhas:
        print(f"Gerando gráfico acadêmico para {linha}...")
        df_raw = carregar_raw_data(run_recente, linha)
        if df_raw is None:
            continue
            
        F = df_raw[["f1_custo", "f2_desconforto"]].values
        idx_knee = _calcular_knee_point(F)
        
        x_cols = [c for c in df_raw.columns if c.startswith("x_")]
        cromossomo = [int(df_raw.iloc[idx_knee][c]) for c in x_cols]
        
        df_resumo = resumo_ciclos(cromossomo, linha)
        fig = gerar_figura_academica(df_resumo, linha)
        
        out_file = os.path.join(_DIR, f"academico_viagens_{linha}.png")
        fig.write_image(out_file, scale=3) # Scale 3 para Altíssima Resolução
        print(f"Salvo: {out_file}")

if __name__ == "__main__":
    main()
