"""
trace_engine.py
---------------
Motor determinístico de trace para o dashboard NSGA-II.

Replica a lógica de MVT_VSP._evaluate() passo a passo e retorna
um DataFrame detalhado por ponto de parada, alimentando todos os
gráficos do dashboard.
"""

import os
import sys
import pickle
import json
from datetime import timedelta, time

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

_DASHBOARD_DIR = os.path.dirname(os.path.abspath(__file__))
_IMPL_DIR = os.path.dirname(_DASHBOARD_DIR)

# Garante imports de shared/
if _IMPL_DIR not in sys.path:
    sys.path.insert(0, _IMPL_DIR)

_PKL_PATH = os.path.join(_IMPL_DIR, "pre_processamento", "data", "03_processed", "estrutura_nsga2.pkl")
_BASELINE_PATH = os.path.join(
    _IMPL_DIR, "pre_processamento", "data", "03_processed", "cromossomo_base.json"
)
_OUT_DIR = os.path.join(_IMPL_DIR, "otimizacao", "out")
_OUT_MULTI_DIR = os.path.join(_IMPL_DIR, "otimizacao", "out_multi_seed")

# ---------------------------------------------------------------------------
# Constantes visuais / labels
# ---------------------------------------------------------------------------

LABEL_TIPO = {0: "Mini", 1: "Convencional", 2: "Padron", 3: "Articulado"}
COR_TIPO = {
    "Mini": "#4fc3f7",
    "Convencional": "#81c784",
    "Padron": "#ffb74d",
    "Articulado": "#e57373",
}
COR_BASELINE = "#b0bec5"
COR_ALERTA = "#ff5252"
PENALIDADE_SOBRA = 3.5

# ---------------------------------------------------------------------------
# Cache de dados pesados
# ---------------------------------------------------------------------------

_ESTRUTURA_CACHE: dict | None = None
_BASELINE_CACHE: dict | None = None


def carregar_estrutura() -> dict:
    """Carrega e faz cache do estrutura_nsga2.pkl."""
    global _ESTRUTURA_CACHE
    if _ESTRUTURA_CACHE is None:
        with open(_PKL_PATH, "rb") as f:
            _ESTRUTURA_CACHE = pickle.load(f)
    return _ESTRUTURA_CACHE


def carregar_baseline() -> dict:
    """Carrega e faz cache do cromossomo_base.json."""
    global _BASELINE_CACHE
    if _BASELINE_CACHE is None:
        if not os.path.exists(_BASELINE_PATH):
            _BASELINE_CACHE = {}
        else:
            with open(_BASELINE_PATH, "r", encoding="utf-8") as f:
                _BASELINE_CACHE = json.load(f)
    return _BASELINE_CACHE


def obter_linha_data(linha_id: str):
    """Retorna LinhaData para a linha solicitada."""
    est = carregar_estrutura()
    return est["dias"]["util"][linha_id]


def obter_frota_dados() -> list[dict]:
    """Retorna lista de dicts de parâmetros de frota (índice = tipo int)."""
    est = carregar_estrutura()
    return est["parametros_frota"]


def obter_cromossomo_baseline(linha_id: str, n_ciclos: int) -> np.ndarray:
    """Retorna cromossomo baseline empírico ou fallback Convencional."""
    bl = carregar_baseline()
    if linha_id in bl:
        return np.array(bl[linha_id]["cromossomo"], dtype=int)
    return np.ones(n_ciclos, dtype=int)  # fallback Convencional


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _min_para_hhmm(minutos: float) -> str:
    """Converte minutos desde meia-noite em string HH:MM."""
    h = int(minutos) // 60
    m = int(minutos) % 60
    return f"{h:02d}:{m:02d}"


def _min_para_datetime(minutos: float) -> pd.Timestamp:
    """Converte minutos desde meia-noite em Timestamp do dia fixo (2000-01-01)."""
    total_seg = int(minutos * 60)
    return pd.Timestamp("2000-01-01") + pd.Timedelta(seconds=total_seg)


def _sentido_linear(ponto_idx: int, n_pontos: int) -> str:
    """Para rotas lineares, classifica ponto como Ida ou Volta."""
    metade = n_pontos // 2
    return "Ida" if ponto_idx < metade else "Volta"


# ---------------------------------------------------------------------------
# Motor principal
# ---------------------------------------------------------------------------

def reconstruir_trace(
    cromossomo: list[int] | np.ndarray,
    linha_id: str,
    estrutura: dict | None = None,
) -> pd.DataFrame:
    """
    Replica a lógica determinística de MVT_VSP._evaluate() ponto a ponto.

    Args:
        cromossomo: array de inteiros [0..3], um por ciclo.
        linha_id:   identificador da linha (ex: '4802A_05').
        estrutura:  dict do pkl (opcional — carregado automaticamente se None).

    Returns:
        DataFrame com colunas:
            ciclo_idx, ciclo_id, sentido, ponto_idx, sequencia_ped,
            hora_passagem_min, hora_passagem_str, hora_passagem_ts,
            embarques, desembarques, lot_nominal, pass_abordo,
            sobra_atual, sobra_acumulada_ponto,
            capacidade, assentos, area_util, tipo_onibus, tipo_label,
            pass_min_viagem_parcial
    """
    if estrutura is None:
        estrutura = carregar_estrutura()

    linha_data = estrutura["dias"]["util"][linha_id]
    frota_dados = estrutura["parametros_frota"]

    ciclos = linha_data.ciclos
    n_pontos = len(ciclos[0].tabela_mestre)
    is_linear = linha_data.rota_tipo == "linear"

    registros = []

    for v, tipo_onibus in enumerate(cromossomo):
        tipo_onibus = int(tipo_onibus)
        ciclo = ciclos[v]
        tabela_mestre = ciclo.tabela_mestre
        frota = frota_dados[tipo_onibus]

        assentos = frota["assentos"]
        capacidade = frota["capacidade"]
        area_util = frota["area_util"]

        array_sobra_anterior = np.zeros(n_pontos)
        pass_anterior = 0.0
        hora_atual_min = ciclo.hora_saida_min
        pass_min_viagem = 0.0

        for i, ponto in enumerate(tabela_mestre):
            desembarques = pass_anterior * ponto.taxa_desembarque
            lot_nominal = (
                pass_anterior + ponto.embarques - desembarques + array_sobra_anterior[i]
            )
            pass_abordo = min(lot_nominal, capacidade)

            # Desconforto sentados
            TS = ponto.tempo_prox_seg * min(pass_abordo, assentos)
            # Passageiros em pé
            pass_pe = max(0.0, pass_abordo - assentos)
            rho = pass_pe / area_util if area_util > 0 else 0.0
            W = 1.0 + rho / 4.0
            TP = ponto.tempo_prox_seg * W * pass_pe
            # Sobras
            sobra_atual = max(0.0, lot_nominal - capacidade)
            TE = ciclo.headway_seg * sobra_atual
            pass_min_viagem += TS + TP + PENALIDADE_SOBRA * TE

            sentido = (
                _sentido_linear(i, n_pontos) if is_linear else "Circular"
            )

            registros.append(
                {
                    "ciclo_idx": v,
                    "ciclo_id": ciclo.ciclo_id,
                    "sentido": sentido,
                    "ponto_idx": i,
                    "sequencia_ped": ponto.sequencia_ped,
                    "hora_passagem_min": hora_atual_min,
                    "hora_passagem_str": _min_para_hhmm(hora_atual_min),
                    "hora_passagem_ts": _min_para_datetime(hora_atual_min),
                    "embarques": ponto.embarques,
                    "desembarques": desembarques,
                    "lot_nominal": lot_nominal,
                    "pass_abordo": pass_abordo,
                    "sobra_atual": sobra_atual,
                    "capacidade": capacidade,
                    "assentos": assentos,
                    "area_util": area_util,
                    "tipo_onibus": tipo_onibus,
                    "tipo_label": LABEL_TIPO[tipo_onibus],
                    "pass_min_viagem_parcial": pass_min_viagem,
                }
            )

            # Avança tempo
            hora_atual_min += ponto.tempo_prox_seg / 60.0
            pass_anterior = pass_abordo
            array_sobra_anterior[i] = sobra_atual

    df = pd.DataFrame(registros)
    return df


# ---------------------------------------------------------------------------
# Funções auxiliares para o dashboard
# ---------------------------------------------------------------------------

def resumo_ciclos(
    cromossomo: list[int] | np.ndarray,
    linha_id: str,
    cromossomo_baseline: np.ndarray | None = None,
) -> pd.DataFrame:
    """
    Retorna DataFrame com uma linha por ciclo (para o Gantt).

    Colunas:
        ciclo_idx, ciclo_id, hora_saida_str, hora_saida_ts, hora_chegada_ts,
        tipo_onibus, tipo_label, tipo_baseline_label,
        mudou_tipo, badge_mudanca,
        custo_ciclo, lot_maxima, tem_sobra,
        aproveitamento_pct
    """
    linha_data = obter_linha_data(linha_id)
    ciclos = linha_data.ciclos
    n_ciclos = len(ciclos)

    if cromossomo_baseline is None:
        cromossomo_baseline = obter_cromossomo_baseline(linha_id, n_ciclos)

    df_trace = reconstruir_trace(cromossomo, linha_id)

    linhas = []
    for v in range(n_ciclos):
        tipo = int(cromossomo[v])
        tipo_bl = int(cromossomo_baseline[v])
        label = LABEL_TIPO[tipo]
        label_bl = LABEL_TIPO[tipo_bl]
        mudou = tipo != tipo_bl

        df_v = df_trace[df_trace["ciclo_idx"] == v]
        lot_max = df_v["pass_abordo"].max() if not df_v.empty else 0.0
        lot_nominal_max = df_v["lot_nominal"].max() if not df_v.empty else 0.0
        tot_embarques = df_v["embarques"].sum() if not df_v.empty else 0.0
        tot_desembarques = df_v["desembarques"].sum() if not df_v.empty else 0.0
        tem_sobra = df_v["sobra_atual"].sum() > 0
        capacidade = df_v["capacidade"].iloc[0] if not df_v.empty else 1.0
        aprov_pct = (lot_max / capacidade * 100) if capacidade > 0 else 0.0

        ciclo = ciclos[v]
        hora_saida_ts = _min_para_datetime(ciclo.hora_saida_min)
        # Hora chegada = última hora_passagem_ts do ciclo
        hora_chegada_ts = df_v["hora_passagem_ts"].max() if not df_v.empty else hora_saida_ts

        if mudou:
            abrev_de = label_bl[:4]
            abrev_para = label[:4]
            # verde se downgrade (menor tipo), laranja se upgrade
            simbolo = "✓" if tipo < tipo_bl else "↑"
            badge = f"{abrev_de} → {abrev_para} {simbolo}"
        else:
            badge = ""

        linhas.append(
            {
                "ciclo_idx": v,
                "ciclo_id": ciclo.ciclo_id,
                "hora_saida_min": ciclo.hora_saida_min,
                "hora_saida_str": _min_para_hhmm(ciclo.hora_saida_min),
                "hora_saida_ts": hora_saida_ts,
                "hora_chegada_ts": hora_chegada_ts,
                "tipo_onibus": tipo,
                "tipo_label": label,
                "tipo_baseline": tipo_bl,
                "tipo_baseline_label": label_bl,
                "mudou_tipo": mudou,
                "badge_mudanca": badge,
                "custo_ciclo": linha_data.custo_por_tipo[tipo],
                "custo_ciclo_baseline": linha_data.custo_por_tipo[tipo_bl],
                "lot_maxima": lot_max,
                "lot_nominal_max": lot_nominal_max,
                "total_embarques": tot_embarques,
                "total_desembarques": tot_desembarques,
                "capacidade": capacidade,
                "tem_sobra": tem_sobra,
                "aproveitamento_pct": aprov_pct,
            }
        )

    return pd.DataFrame(linhas)


def listar_runs() -> list[str]:
    """
    Lista todas as execuções disponíveis em `otimizacao/out_multi_seed/` e `otimizacao/out/`,
    ordenadas da run mais recente para a mais antiga (e de `seed_01` a `seed_N` dentro de cada run).
    """
    grupos: list[tuple[str, list[str]]] = []

    if os.path.exists(_OUT_MULTI_DIR):
        for run_ts in sorted(os.listdir(_OUT_MULTI_DIR), reverse=True):
            run_path = os.path.join(_OUT_MULTI_DIR, run_ts)
            if not os.path.isdir(run_path):
                continue
            seeds = sorted(
                d for d in os.listdir(run_path)
                if d.startswith("seed_") and os.path.isdir(os.path.join(run_path, d))
            )
            if seeds:
                grupos.append((run_ts, [f"out_multi_seed/{run_ts}/{s}" for s in seeds]))
            else:
                grupos.append((run_ts, [f"out_multi_seed/{run_ts}"]))

    if os.path.exists(_OUT_DIR):
        for run_ts in sorted(os.listdir(_OUT_DIR), reverse=True):
            run_path = os.path.join(_OUT_DIR, run_ts)
            if os.path.isdir(run_path):
                grupos.append((run_ts, [f"out/{run_ts}"]))

    grupos.sort(key=lambda item: item[0], reverse=True)
    runs: list[str] = []
    for _, itens in grupos:
        runs.extend(itens)
    return runs


def _resolver_dir_run(run_id: str) -> str:
    """Resolve o identificador de run (`out/...`, `out_multi_seed/...` ou legado) para caminho absoluto."""
    norm = run_id.replace("\\", "/").strip("/")
    if norm.startswith("out_multi_seed/"):
        rel = norm[len("out_multi_seed/"):]
        return os.path.join(_OUT_MULTI_DIR, *rel.split("/"))
    if norm.startswith("out/"):
        rel = norm[len("out/"):]
        return os.path.join(_OUT_DIR, *rel.split("/"))

    # Fallback para chamadas legadas sem prefixo
    cand_out = os.path.join(_OUT_DIR, *norm.split("/"))
    if os.path.exists(cand_out):
        return cand_out
    cand_multi = os.path.join(_OUT_MULTI_DIR, *norm.split("/"))
    if os.path.exists(os.path.join(cand_multi, "seed_01")):
        return os.path.join(cand_multi, "seed_01")
    return cand_multi


def carregar_raw_data(run_id: str, linha_id: str) -> pd.DataFrame | None:
    """Carrega raw_data.csv de uma run específica (em `out/` ou `out_multi_seed/`)."""
    base_dir = _resolver_dir_run(run_id)
    path = os.path.join(base_dir, linha_id, "raw_data.csv")
    if not os.path.exists(path):
        return None
    return pd.read_csv(path)


def calcular_objetivos_baseline(linha_id: str) -> tuple[float, float]:
    """Avalia (f1_custo, f2_desconforto) do cromossomo baseline."""
    linha_data = obter_linha_data(linha_id)
    n_ciclos = len(linha_data.ciclos)
    cromossomo_bl = obter_cromossomo_baseline(linha_id, n_ciclos)

    # f1 = soma de custos por ciclo
    f1 = sum(linha_data.custo_por_tipo[int(t)] for t in cromossomo_bl)

    # f2 = reusa trace
    df = reconstruir_trace(cromossomo_bl, linha_id)
    # pass_min_viagem_parcial é cumulativo dentro do ciclo; pega o max por ciclo
    f2 = (
        df.groupby("ciclo_idx")["pass_min_viagem_parcial"].max().sum()
        if not df.empty
        else 0.0
    )
    return float(f1), float(f2)
