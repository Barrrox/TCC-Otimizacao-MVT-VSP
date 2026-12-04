"""
app.py
------
Dashboard interativo NSGA-II — Face Validity.
Execute: streamlit run dashboard/app.py
"""

import os
import sys
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ---------------------------------------------------------------------------
# Setup de path (permite rodar de qualquer CWD)
# ---------------------------------------------------------------------------
_DASHBOARD_DIR = os.path.dirname(os.path.abspath(__file__))
_IMPL_DIR = os.path.dirname(_DASHBOARD_DIR)
if _IMPL_DIR not in sys.path:
    sys.path.insert(0, _IMPL_DIR)

from dashboard.trace_engine import (
    LABEL_TIPO,
    COR_TIPO,
    COR_BASELINE,
    COR_ALERTA,
    listar_runs,
    carregar_raw_data,
    obter_linha_data,
    obter_frota_dados,
    obter_cromossomo_baseline,
    calcular_objetivos_baseline,
    reconstruir_trace,
    resumo_ciclos,
    _min_para_hhmm,
)

# ---------------------------------------------------------------------------
# Configuração Streamlit
# ---------------------------------------------------------------------------

CORES_ACADEMICAS = {
    "Mini": "#81c784",          # Verde claro
    "Convencional": "#42a5f5",  # Azul
    "Padron": "#ffb74d",        # Laranja
    "Articulado": "#ab47bc"     # Roxo
}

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
        title=dict(text=f"Análise de Lotação vs Capacidade (Linha {linha_id})", font=dict(color="black", size=16)),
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

st.set_page_config(
    page_title="NSGA-II Dashboard — MVT-VSP",
    page_icon="🚌",
    layout="wide",
    initial_sidebar_state="expanded",
)

# CSS: Dark Mode + sidebar fixa + KPI cards + badges
st.markdown(
    """
    <style>
    /* Fundo geral */
    .stApp { background-color: #1a1a2e; color: #ffffff; }
    [data-testid="stSidebar"] { background-color: #16213e; }
    [data-testid="stSidebar"] .stRadio label,
    [data-testid="stSidebar"] .stSelectbox label,
    [data-testid="stSidebar"] .stSelectbox div { color: #ffffff !important; }

    /* Métricas */
    [data-testid="metric-container"] {
        background: #0f3460;
        border-radius: 8px;
        padding: 12px 16px;
        border: 1px solid #1a4a7a;
    }
    [data-testid="stMetricLabel"] { color: #b0bec5 !important; font-size: 0.78rem; }
    [data-testid="stMetricValue"] { color: #ffffff !important; font-size: 1.4rem; font-weight: 700; }
    [data-testid="stMetricDelta"] { font-size: 0.82rem; }

    /* Badges pill */
    .badge-pill {
        display: inline-block;
        border-radius: 99px;
        padding: 3px 12px;
        font-size: 0.78rem;
        font-weight: 700;
        margin-right: 6px;
    }
    .badge-change-up   { background:#ff5252; color:#fff; }
    .badge-change-down { background:#4caf50; color:#fff; }
    .badge-same        { background:#455a64; color:#cfd8dc; }
    .badge-baseline    { background:#455a64; color:#cfd8dc; }

    /* Títulos de seção */
    .section-title {
        font-size: 0.72rem;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        color: #b0bec5;
        margin-bottom: 4px;
    }

    /* Divider */
    hr { border-color: #1e3a5f; margin: 16px 0; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Estado de sessão — soluções selecionadas
# ---------------------------------------------------------------------------
if "solucao_idx" not in st.session_state:
    st.session_state.solucao_idx = 0
if "ciclo_selecionado" not in st.session_state:
    st.session_state.ciclo_selecionado = 0

# ---------------------------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🚌 MVT-VSP Dashboard")
    st.markdown('<p class="section-title">Linha</p>', unsafe_allow_html=True)
    linha_selecionada = st.radio(
        "linha_radio",
        options=["4802A_05", "638_01", "3030_01", "8350_02"],
        index=0,
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown('<p class="section-title">Run (out / out_multi_seed)</p>', unsafe_allow_html=True)
    runs_disponiveis = listar_runs()
    if not runs_disponiveis:
        st.warning("Nenhuma run encontrada em otimizacao/out/ ou otimizacao/out_multi_seed/")
        st.stop()

    run_selecionada = st.selectbox(
        "run_select",
        options=runs_disponiveis,
        index=0,
        label_visibility="collapsed",
    )

    st.markdown("---")

    # Legenda Codebook — permanente
    frota_dados = obter_frota_dados()
    st.markdown('<p class="section-title">Legenda</p>', unsafe_allow_html=True)
    for tipo_int, label in LABEL_TIPO.items():
        cap = frota_dados[tipo_int]["capacidade"]
        assentos = frota_dados[tipo_int]["assentos"]
        cor = COR_TIPO[label]
        st.markdown(
            f'<span class="badge-pill" style="background:{cor};color:#000;">'
            f'{label}</span> cap={cap:.0f} | ass={assentos}',
            unsafe_allow_html=True,
        )

# ---------------------------------------------------------------------------
# Carga de dados da run selecionada
# ---------------------------------------------------------------------------
df_raw = carregar_raw_data(run_selecionada, linha_selecionada)
if df_raw is None:
    st.error(
        f"raw_data.csv não encontrado para run={run_selecionada}, linha={linha_selecionada}"
    )
    st.stop()

linha_data = obter_linha_data(linha_selecionada)
n_ciclos = len(linha_data.ciclos)
cromossomo_bl = obter_cromossomo_baseline(linha_selecionada, n_ciclos)

# Colunas x_0..x_n
x_cols = [c for c in df_raw.columns if c.startswith("x_")]
n_solucoes = len(df_raw)

# Baseline objetivos (calculado uma vez e cacheado)
@st.cache_data(show_spinner=False)
def _get_baseline_obj(linha_id: str) -> tuple[float, float]:
    return calcular_objetivos_baseline(linha_id)

f1_bl, f2_bl = _get_baseline_obj(linha_selecionada)

# ---------------------------------------------------------------------------
# ① NAVEGADOR DO PARETO FRONT
# ---------------------------------------------------------------------------
st.markdown("### 📊 Frente de Pareto")

col_scatter, col_meta = st.columns([2, 1])

with col_scatter:
    # Slider para navegação linear (por custo crescente)
    df_sorted = df_raw.sort_values("f1_custo").reset_index(drop=True)
    if st.session_state.solucao_idx >= n_solucoes:
        st.session_state.solucao_idx = 0
    idx_slider = st.slider(
        "Solução (ordenada por custo crescente)",
        min_value=0,
        max_value=n_solucoes - 1,
        value=min(st.session_state.solucao_idx, n_solucoes - 1),
        key="slider_pareto",
    )
    st.session_state.solucao_idx = idx_slider

    # Scatter Pareto
    df_plot = df_sorted.copy()
    df_plot["_sel"] = df_plot.index == idx_slider
    df_plot["_size"] = df_plot["_sel"].map({True: 18, False: 9})
    df_plot["_cor"] = df_plot["_sel"].map({True: "#ffd600", False: "#64b5f6"})
    df_plot["_label"] = df_plot.apply(
        lambda r: f"Sol {int(r.name)} ★" if r["_sel"] else f"Sol {int(r.name)}", axis=1
    )

    fig_pareto = px.scatter(
        df_plot,
        x="f1_custo",
        y="f2_desconforto",
        color="_cor",
        color_discrete_map="identity",
        size="_size",
        hover_name="_label",
        hover_data={"f1_custo": ":.2f", "f2_desconforto": ":.0f", "_sel": False, "_size": False, "_cor": False},
        labels={"f1_custo": "f1 — Custo (R$)", "f2_desconforto": "f2 — Desconforto (pass·min)"},
    )

    # Ponto Baseline com ★
    fig_pareto.add_trace(
        go.Scatter(
            x=[f1_bl],
            y=[f2_bl],
            mode="markers+text",
            marker=dict(color=COR_BASELINE, size=16, symbol="star"),
            text=["★ Baseline"],
            textposition="top right",
            textfont=dict(color=COR_BASELINE),
            name="Baseline SUMOB",
            hovertemplate=(
                f"<b>Baseline SUMOB</b><br>"
                f"f1={f1_bl:.2f}<br>f2={f2_bl:.0f}<extra></extra>"
            ),
        )
    )

    fig_pareto.update_layout(
        paper_bgcolor="#1a1a2e",
        plot_bgcolor="#0f3460",
        font=dict(color="#ffffff"),
        showlegend=False,
        margin=dict(l=0, r=0, t=10, b=0),
        height=280,
        xaxis=dict(gridcolor="#1e3a5f"),
        yaxis=dict(gridcolor="#1e3a5f"),
    )
    st.plotly_chart(fig_pareto, use_container_width=True)

# Solução atual
sol_atual = df_sorted.iloc[idx_slider]
f1_atual = float(sol_atual["f1_custo"])
f2_atual = float(sol_atual["f2_desconforto"])
cromossomo_atual = [int(sol_atual[c]) for c in x_cols]

with col_meta:
    st.markdown("<br>", unsafe_allow_html=True)
    d1 = f1_atual - f1_bl
    d2 = f2_atual - f2_bl
    st.metric(
        "f1 — Custo (R$)",
        f"R$ {f1_atual:,.2f}",
        delta=f"{'-' if d1 < 0 else '+'}R$ {abs(d1):,.2f} vs Baseline",
        delta_color="inverse",
    )
    st.metric(
        "f2 — Desconforto (pass·min)",
        f"{f2_atual:,.0f}",
        delta=f"{d2:+,.0f} vs Baseline",
        delta_color="inverse",
    )
    st.caption(
        f"Baseline: R$ {f1_bl:,.2f} | {f2_bl:,.0f} pass·min  \n"
        f"Frente de Pareto: {n_solucoes} soluções"
    )

st.markdown("---")

# ---------------------------------------------------------------------------
# ② VISÃO MACRO: FLUXO E LOTAÇÃO DO DIA
# ---------------------------------------------------------------------------
st.markdown("### 📅 Macro-Fluxo do Dia")

@st.cache_data(show_spinner=False)
def _get_resumo(crom_tuple: tuple, linha_id: str) -> pd.DataFrame:
    return resumo_ciclos(list(crom_tuple), linha_id)

df_resumo = _get_resumo(tuple(cromossomo_atual), linha_selecionada)

# Prepara dados
ciclos_x = [f"C{int(r['ciclo_id']):02d} - {r['hora_saida_str']}" for _, r in df_resumo.iterrows()]
custom_data = [[int(r["ciclo_idx"])] for _, r in df_resumo.iterrows()]
cores_barras = [COR_TIPO.get(r["tipo_label"], "#ffffff") for _, r in df_resumo.iterrows()]

fig_macro = go.Figure()

# Total de Passageiros Atendidos (Barra)
fig_macro.add_trace(go.Bar(
    x=ciclos_x,
    y=df_resumo["total_embarques"],
    name="Total Atendidos",
    marker_color="#455a64", # Cinza/Azul neutro para destacar as linhas
    opacity=0.6,
    customdata=custom_data,
    hovertemplate="<b>%{x}</b><br>Total Atendidos: %{y:.0f}<extra></extra>"
))

# Lotação Nominal Máxima (Barra)
fig_macro.add_trace(go.Bar(
    x=ciclos_x,
    y=df_resumo["lot_nominal_max"],
    name="Lot. Nominal Máx",
    marker=dict(color=cores_barras, line=dict(width=1, color="white")),
    customdata=custom_data,
    hovertemplate="<b>%{x}</b><br>Lot. Máxima: %{y:.1f}<extra></extra>"
))

# Destaca a Superlotação (Ponta da barra que excedeu a capacidade)
excesso = [max(0, lot - cap) for lot, cap in zip(df_resumo["lot_nominal_max"], df_resumo["capacidade"])]
if any(v > 0 for v in excesso):
    fig_macro.add_trace(go.Bar(
        x=ciclos_x,
        y=excesso,
        base=df_resumo["capacidade"],
        name="Superlotação",
        marker=dict(color="rgba(255, 82, 82, 0.85)", line=dict(width=1, color="white"), pattern=dict(shape="/", fgcolor="#ffffff")),
        hoverinfo="skip"
    ))
    
    # Adicionar ícone de exclamação no topo das barras com excesso
    x_alerta = [x for x, exc in zip(ciclos_x, excesso) if exc > 0]
    y_alerta = [lot + (max(df_resumo["lot_nominal_max"]) * 0.05) for lot, exc in zip(df_resumo["lot_nominal_max"], excesso) if exc > 0]
    
    fig_macro.add_trace(go.Scatter(
        x=x_alerta,
        y=y_alerta,
        mode="text",
        text=["!"] * len(x_alerta),
        textfont=dict(size=24, color="#ff5252", family="Arial Black"),
        name="Alerta Lotação",
        hoverinfo="skip"
    ))

# Capacidade do ônibus escolhido (Step line por último para ficar em primeiro plano)
fig_macro.add_trace(go.Scatter(
    x=ciclos_x,
    y=df_resumo["capacidade"],
    name="Capacidade",
    mode="lines",
    line=dict(color=COR_ALERTA, width=3, dash="dash", shape="vh"),
    customdata=custom_data,
    hoverinfo="skip"
))

# Scroll horizontal via layout width
largura = max(1000, len(df_resumo) * 50)

fig_macro.update_layout(
    paper_bgcolor="#1a1a2e",
    plot_bgcolor="#0f3460",
    font=dict(color="#ffffff"),
    barmode="overlay",
    hovermode="x unified",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    margin=dict(l=10, r=10, t=60, b=10),
    height=450,
    width=largura,
    clickmode="event+select"
)
fig_macro.update_xaxes(tickangle=45, gridcolor="#1e3a5f")
fig_macro.update_yaxes(title="Passageiros", gridcolor="#1e3a5f")

st.markdown("<div style='width: 100%; overflow-x: auto;'>", unsafe_allow_html=True)
macro_event = st.plotly_chart(
    fig_macro, use_container_width=False, on_select="rerun", key="macro_chart"
)
st.markdown("</div>", unsafe_allow_html=True)

try:
    fig_academica = gerar_figura_academica(df_resumo, linha_selecionada)
    img_bytes = fig_academica.to_image(format="png", width=1200, height=500, scale=3)
    st.download_button(
        label="📥 Baixar Gráfico Acadêmico (PNG)",
        data=img_bytes,
        file_name=f"academico_{linha_selecionada}_sol_{idx_slider}.png",
        mime="image/png"
    )
except Exception as e:
    st.error(f"Não foi possível gerar a imagem PNG. Verifique se o pacote 'kaleido' está instalado. Erro: {e}")

# Detecta clique no Gráfico Macro
if macro_event and macro_event.get("selection", {}).get("points"):
    pt = macro_event["selection"]["points"][0]
    cidx = pt.get("customdata", [None])[0]
    if cidx is not None:
        st.session_state.ciclo_selecionado = int(cidx)

st.markdown("---")

# ---------------------------------------------------------------------------
# ③ PAINEL DE DETALHES DA VIAGEM
# ---------------------------------------------------------------------------
ciclo_idx = st.session_state.ciclo_selecionado

# Garante validade
ciclo_idx = min(ciclo_idx, n_ciclos - 1)

ciclo_row = df_resumo.iloc[ciclo_idx]
ciclo_obj = linha_data.ciclos[ciclo_idx]
tipo_label = ciclo_row["tipo_label"]
tipo_bl_label = ciclo_row["tipo_baseline_label"]
mudou = ciclo_row["mudou_tipo"]

# Header
hora_saida = ciclo_row["hora_saida_str"]
df_trace_ciclo_full = None  # lazy

@st.cache_data(show_spinner=False)
def _get_trace_full(crom_tuple: tuple, linha_id: str) -> pd.DataFrame:
    return reconstruir_trace(list(crom_tuple), linha_id)

df_trace_full = _get_trace_full(tuple(cromossomo_atual), linha_selecionada)
df_trace_ciclo = df_trace_full[df_trace_full["ciclo_idx"] == ciclo_idx].copy()

# Hora chegada
hora_chegada = _min_para_hhmm(df_trace_ciclo["hora_passagem_min"].max()) if not df_trace_ciclo.empty else "?"

st.markdown(
    f"### 🔍 Viagem {ciclo_obj.ciclo_id} — {linha_selecionada} — {hora_saida} → {hora_chegada}"
)

# Badges
cor_tipo = COR_TIPO.get(tipo_label, "#ffffff")
cls_badge = "badge-change-up" if ciclo_row["tipo_onibus"] > ciclo_row["tipo_baseline"] else "badge-change-down"
if not mudou:
    cls_badge = "badge-same"

seta = " ⟶ " if mudou else ""
badge_html = (
    f'<span class="badge-pill" style="background:{cor_tipo};color:#000;">{tipo_label}</span>'
    f'<span class="badge-pill badge-baseline">{tipo_bl_label} (baseline)</span>'
)
if mudou:
    badge_html += (
        f'<span class="badge-pill {cls_badge}">'
        + ("↑ Upgrade" if ciclo_row["tipo_onibus"] > ciclo_row["tipo_baseline"] else "↓ Downgrade")
        + "</span>"
    )
st.markdown(badge_html, unsafe_allow_html=True)
st.markdown("<br>", unsafe_allow_html=True)

# **6.2 KPI Cards**
k1, k2, k3, k4 = st.columns(4)
custo_atual_ciclo = float(ciclo_row["custo_ciclo"])
custo_bl_ciclo = float(ciclo_row["custo_ciclo_baseline"])
lot_max = float(ciclo_row["lot_maxima"])
capacidade = float(ciclo_row["capacidade"])
total_sobras = float(df_trace_ciclo["sobra_atual"].sum()) if not df_trace_ciclo.empty else 0.0
aprov = ciclo_row["aproveitamento_pct"]

with k1:
    delta_custo_ciclo = custo_atual_ciclo - custo_bl_ciclo
    st.metric(
        "Custo da Viagem",
        f"R$ {custo_atual_ciclo:.2f}",
        delta=f"{'-' if delta_custo_ciclo < 0 else '+'}R$ {abs(delta_custo_ciclo):,.2f} vs Baseline",
        delta_color="inverse",
    )
with k2:
    st.metric(
        "Lotação Máxima",
        f"{lot_max:.0f} / {capacidade:.0f}",
    )
with k3:
    st.metric(
        "Total de Sobras",
        f"{total_sobras:.0f} pass.",
        delta="⚠ Alerta" if total_sobras > 0 else "OK",
        delta_color="off" if total_sobras == 0 else "inverse",
    )
with k4:
    st.metric("Aproveitamento de Frota", f"{aprov:.1f}%")
    cor_prog = (
        "red" if aprov > 100 else ("green" if 60 <= aprov <= 90 else "orange")
    )
    st.progress(min(aprov / 100, 1.0))

st.markdown("<br>", unsafe_allow_html=True)

# **6.3 + 6.4 — Combo Chart (shared_xaxes)**
if df_trace_ciclo.empty:
    st.info("Sem dados de trace para este ciclo.")
else:
    nomes_pontos = [
        f"P{int(r['sequencia_ped'])} {r['hora_passagem_str']}"
        for _, r in df_trace_ciclo.iterrows()
    ]
    xs = list(range(len(df_trace_ciclo)))
    cap_val = float(df_trace_ciclo["capacidade"].iloc[0])
    assentos_val = int(df_trace_ciclo["assentos"].iloc[0])

    # Hover rico para combo chart
    hover_combo = [
        (
            f"<b>P{int(r['sequencia_ped'])} — {r['hora_passagem_str']}</b><br>"
            f"Lot. Nominal: {r['lot_nominal']:.1f}<br>"
            f"Pass. a bordo: {r['pass_abordo']:.1f}<br>"
            f"Embarques: {r['embarques']:.1f}<br>"
            f"Desembarques: {r['desembarques']:.1f}<br>"
            f"Sobra: {r['sobra_atual']:.1f}<br>"
            f"Hora: {r['hora_passagem_str']}"
        )
        for _, r in df_trace_ciclo.iterrows()
    ]

    fig_combo = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.08,
        subplot_titles=["Lotação por Ponto de Parada", "Fluxo de Embarques/Desembarques"],
        row_heights=[0.6, 0.4],
    )

    # Barras lotação nominal
    fig_combo.add_trace(
        go.Bar(
            x=xs,
            y=df_trace_ciclo["lot_nominal"].tolist(),
            name="Lot. Nominal",
            marker_color="#4fc3f7",
            opacity=0.5,
            hovertemplate="%{customdata}<extra></extra>",
            customdata=hover_combo,
        ),
        row=1,
        col=1,
    )
    # Linha pass_abordo
    fig_combo.add_trace(
        go.Scatter(
            x=xs,
            y=df_trace_ciclo["pass_abordo"].tolist(),
            name="Pass. a Bordo",
            mode="lines+markers",
            line=dict(color="#ffffff", width=2),
            marker=dict(size=4),
            hovertemplate="%{customdata}<extra></extra>",
            customdata=hover_combo,
        ),
        row=1,
        col=1,
    )
    # hline capacidade
    fig_combo.add_hline(
        y=cap_val,
        line=dict(color=COR_ALERTA, dash="dash", width=2),
        row=1,
        col=1,
        annotation_text=f"Cap. {cap_val:.0f}",
        annotation_font_color=COR_ALERTA,
    )
    # Área de alerta acima da capacidade
    y_above = [max(0, v - cap_val) for v in df_trace_ciclo["lot_nominal"].tolist()]
    fig_combo.add_trace(
        go.Bar(
            x=xs,
            y=y_above,
            base=[cap_val] * len(xs),
            name="Zona de Alerta",
            marker_color="rgba(255,82,82,0.25)",
            hoverinfo="skip",
        ),
        row=1,
        col=1,
    )

    # Waterfall Fluxo
    embarques = df_trace_ciclo["embarques"].tolist()
    desembarques = [-v for v in df_trace_ciclo["desembarques"].tolist()]
    sobras = df_trace_ciclo["sobra_atual"].tolist()

    measures_wf = ["relative"] * len(xs)
    y_wf = embarques  # base embarques (verde)

    fig_combo.add_trace(
        go.Waterfall(
            x=xs,
            y=embarques,
            measure=measures_wf,
            name="Embarques",
            increasing=dict(marker_color="#4caf50"),
            decreasing=dict(marker_color="#e57373"),
            connector=dict(line=dict(color="#455a64")),
            hovertemplate="Embarques: %{y:.1f}<extra></extra>",
        ),
        row=2,
        col=1,
    )
    # Desembarques (barras vermelhas separadas)
    fig_combo.add_trace(
        go.Bar(
            x=xs,
            y=desembarques,
            name="Desembarques",
            marker_color="#e57373",
            hovertemplate="Desembarques: %{y:.1f}<extra></extra>",
        ),
        row=2,
        col=1,
    )
    # Sobras (barras laranjas flutuantes acima do zero)
    fig_combo.add_trace(
        go.Bar(
            x=xs,
            y=sobras,
            name="Sobras",
            marker_color="#ffb74d",
            hovertemplate="Sobras: %{y:.1f}<extra></extra>",
        ),
        row=2,
        col=1,
    )

    # Eixo X com labels reduzidos (a cada 5 pontos)
    tick_step = max(1, len(xs) // 20)
    tickvals = list(range(0, len(xs), tick_step))
    ticktext = [nomes_pontos[i] for i in tickvals]

    fig_combo.update_layout(
        paper_bgcolor="#1a1a2e",
        plot_bgcolor="#0f3460",
        font=dict(color="#ffffff"),
        height=600,
        barmode="overlay",
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        margin=dict(l=10, r=10, t=60, b=10),
    )
    fig_combo.update_xaxes(
        tickvals=tickvals,
        ticktext=ticktext,
        tickangle=45,
        gridcolor="#1e3a5f",
        tickfont=dict(size=9),
    )
    fig_combo.update_yaxes(gridcolor="#1e3a5f")
    # Cor fundo subplots
    fig_combo.update_xaxes(showgrid=True)
    for ann in fig_combo.layout.annotations:
        ann.font.color = "#b0bec5"
        ann.font.size = 11

    st.plotly_chart(fig_combo, use_container_width=True)

# Seletor manual de ciclo (fallback quando clique no Gantt não funcionar)
st.markdown("---")
st.caption("Selecione ciclo manualmente (ou clique no Gantt acima):")
novo_ciclo = st.number_input(
    "Ciclo (0-indexed)",
    min_value=0,
    max_value=n_ciclos - 1,
    value=ciclo_idx,
    step=1,
    key="ciclo_manual",
)
if novo_ciclo != ciclo_idx:
    st.session_state.ciclo_selecionado = int(novo_ciclo)
    st.rerun()
