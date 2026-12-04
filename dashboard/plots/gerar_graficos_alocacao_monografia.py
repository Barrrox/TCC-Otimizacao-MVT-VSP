"""
gerar_graficos_alocacao_monografia.py
--------------------------------------
Gera os gráficos acadêmicos de alocação de frota e nível de lotação viagem a viagem
para a Monografia a partir dos resultados da Seed 1 da bateria multi-seed mais recente.

Configurações visuais:
- Título interno removido (title=None), pois a legenda da figura no LaTeX já identifica o gráfico.
- Legenda mantida no topo com as classes de veículos, capacidade livre e superlotação.
- Alta resolução via Kaleido (scale=3, 1200x500 px -> 3600x1500 px).

Destino dos arquivos:
- Salva diretamente em `Monografia/Imagens/` com os nomes originais referenciados no texto
  (`academico_638_01_sol_14.png`, etc.) e também com a numeração real dos índices da nova frente
  (`academico_638_01_sol_12.png`, etc.).
"""

import os
import sys
import shutil
import numpy as np
import pandas as pd
import plotly.graph_objects as go

# Setup de paths
_DIR = os.path.dirname(os.path.abspath(__file__))
_DASHBOARD_DIR = os.path.dirname(_DIR)
_IMPL_DIR = os.path.dirname(_DASHBOARD_DIR)
_ROOT_DIR = os.path.dirname(_IMPL_DIR)

for _p in (_IMPL_DIR, _DASHBOARD_DIR, os.path.join(_IMPL_DIR, "otimizacao"), os.path.join(_IMPL_DIR, "otimizacao", "src")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from dashboard.trace_engine import resumo_ciclos, carregar_raw_data
from otimizacao.src.relatorio import _calcular_knee_point

# Cores Acadêmicas padronizadas
CORES_ACADEMICAS = {
    "Mini": "#81c784",          # Verde claro
    "Convencional": "#42a5f5",  # Azul
    "Padron": "#ffb74d",        # Laranja
    "Articulado": "#ab47bc"     # Roxo
}

DEST_DIR = os.path.join(_ROOT_DIR, "Monografia", "Imagens")
RUN_SEED_01 = "out_multi_seed/20261020_164549/seed_01"


def gerar_figura_sem_titulo(df_resumo: pd.DataFrame) -> go.Figure:
    """Gera a figura de alocação e lotação viagem a viagem sem título e com legenda limpa."""
    ciclos_x = [str(r['hora_saida_str']) for _, r in df_resumo.iterrows()]
    capacidades = df_resumo["capacidade"].tolist()
    lotacoes = df_resumo["lot_nominal_max"].tolist()

    fig = go.Figure()

    # Trace 1: Capacidade (Fundo Cinza claro)
    fig.add_trace(go.Bar(
        x=ciclos_x,
        y=capacidades,
        name="Capacidade Livre",
        marker_color="#f5f5f5",
        marker_line=dict(color="#bdbdbd", width=1),
        hoverinfo="skip"
    ))

    # Preparar dados para Lotação e Superlotação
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

    # Trace 3: Superlotação (Vermelho Sólido)
    if any(v > 0 for v in excesso):
        x_exc = [x for x, exc in zip(ciclos_x, excesso) if exc > 0]
        y_exc = [exc for exc in excesso if exc > 0]
        base_exc = [cap for cap, exc in zip(capacidades, excesso) if exc > 0]

        fig.add_trace(go.Bar(
            x=x_exc,
            y=y_exc,
            base=base_exc,
            name="Superlotação",
            marker_color="#d32f2f",
            marker_line=dict(color="#b71c1c", width=1)
        ))

    # Legenda para os tipos de ônibus presentes
    for tipo, cor in CORES_ACADEMICAS.items():
        if tipo in df_resumo["tipo_label"].values:
            fig.add_trace(go.Bar(
                x=[None], y=[None],
                name=f"Frota: {tipo}",
                marker_color=cor,
                marker_line=dict(color="#424242", width=0.5)
            ))

    # Layout Acadêmico (SEM TÍTULO)
    fig.update_layout(
        title=None,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(color="black", family="Arial"),
        barmode="overlay",
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5,
            bordercolor="#e0e0e0", borderwidth=1, bgcolor="white"
        ),
        margin=dict(l=50, r=20, t=50, b=50),
        width=1200,
        height=500
    )

    # Reduz número de labels no eixo X para manter clareza visual
    tickvals = list(range(0, len(ciclos_x), max(1, len(ciclos_x) // 15)))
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
    print("=" * 60)
    print("Gerando Gráficos de Alocação de Frota para a Monografia")
    print(f"Origem dos dados: {RUN_SEED_01}")
    print(f"Destino: {DEST_DIR}")
    print("=" * 60)

    os.makedirs(DEST_DIR, exist_ok=True)

    linhas = ["638_01", "3030_01", "8350_02", "4802A_05"]

    for linha in linhas:
        print(f"\n--- Linha {linha} ---")
        df_raw = carregar_raw_data(RUN_SEED_01, linha)
        if df_raw is None:
            print(f"[ERRO] raw_data.csv não encontrado para {linha} em {RUN_SEED_01}")
            continue

        # Ordenar por custo crescente, exatamente como no dashboard
        df_sorted = df_raw.sort_values("f1_custo").reset_index(drop=True)
        F = df_sorted[["f1_custo", "f2_desconforto"]].to_numpy()
        x_cols = [c for c in df_sorted.columns if c.startswith("x_")]

        idx_knee = _calcular_knee_point(F)
        idx_min_custo = int(np.argmin(F[:, 0]))
        idx_min_desconf = int(np.argmin(F[:, 1]))

        # Definir quais soluções exportar para cada linha
        tarefas = []
        # Todas as linhas exportam o Ponto Médio
        tarefas.append(("Ponto Médio", idx_knee))

        # A linha 3030-01 também exporta Menor Custo e Menor Desconforto
        if linha == "3030_01":
            tarefas.append(("Menor Custo", idx_min_custo))
            tarefas.append(("Menor Desconforto", idx_min_desconf))

        for desc, idx in tarefas:
            cromossomo = [int(df_sorted.iloc[idx][c]) for c in x_cols]
            f1_val = float(F[idx, 0])
            f2_val = float(F[idx, 1])
            print(f"  -> Exportando {desc} (index={idx}): f1=R${f1_val:,.2f}, f2={f2_val:,.0f} pass·seg")

            df_resumo = resumo_ciclos(cromossomo, linha)
            fig = gerar_figura_sem_titulo(df_resumo)

            # 1. Nome com o novo índice
            novo_nome = f"academico_{linha}_sol_{idx}.png"
            novo_path = os.path.join(DEST_DIR, novo_nome)
            fig.write_image(novo_path, scale=3)
            print(f"     [SALVO] {novo_path}")

            # 2. Mapeamento para o nome no texto atual da Monografia para compatibilidade imediata
            nome_texto_compat = None
            if linha == "638_01" and desc == "Ponto Médio":
                nome_texto_compat = "academico_638_01_sol_14.png"
            elif linha == "3030_01" and desc == "Ponto Médio":
                nome_texto_compat = "academico_3030_01_sol_28.png"
            elif linha == "3030_01" and desc == "Menor Custo":
                nome_texto_compat = "academico_3030_01_sol_0.png"
            elif linha == "3030_01" and desc == "Menor Desconforto":
                nome_texto_compat = "academico_3030_01_sol_94.png"
            elif linha == "8350_02" and desc == "Ponto Médio":
                nome_texto_compat = "academico_8350_02_sol_4.png"
            elif linha == "4802A_05" and desc == "Ponto Médio":
                nome_texto_compat = "academico_4802A_05_sol_37.png"

            if nome_texto_compat and nome_texto_compat != novo_nome:
                compat_path = os.path.join(DEST_DIR, nome_texto_compat)
                shutil.copy2(novo_path, compat_path)
                print(f"     [COMPAT] Copiado para nome referenciado no texto: {compat_path}")

    print("\n" + "=" * 60)
    print("Processamento concluído com sucesso!")
    print("=" * 60)


if __name__ == "__main__":
    main()
