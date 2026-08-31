"""
montar_estrutura_entrada.py
----------------------------
Nó terminal do pipeline de pré-processamento.
Monta a estrutura de entrada unificada para o NSGA-II e serializa em .pkl.

Fontes consumidas (data/02_intermed/)
--------------------------------------
    linha_linha/headways/{linha}.csv
    linha_linha/embarques_rateados/{linha}/util.csv
    linha_linha/taxas_desembarque/{linha}/util.csv
    linha_linha/tempos_por_ponto/{linha}.csv   ← superset de distancias_pontos
    geral/cvkm_por_tipo.json
    geral/parametros_frota.json

Saída
-----
    data/03_processed/estrutura_nsga2.pkl

Hierarquia Python gerada
------------------------
    estrutura_final: dict = {
        'dias': {
            'util': {
                '638_01':   LinhaData,
                '4802A_05': LinhaData,
                ...
            }
        },
        'parametros_frota': {
            'MINIÔNIBUS': { ... },
            'CONVENCIONAL': { ... },
            ...
        }
    }

ADRs referenciados
------------------
    - Tolerância ±20 min para nearest-match Ciclo_ID ↔ viagem real (a documentar)
    - Nomenclatura ABNT em custo_por_tipo (MINIÔNIBUS, CONVENCIONAL, BRT PADRON, BRT ARTICULADO)
    - Linhas circulares (638_01, 3030_01): tabela_mestre contém apenas PEDs_Ida
    - Último PED de cada sentido: taxa_desembarque=1.0 (ônibus esvazia no terminal)
    - cvkm_por_tipo.json usa chaves ABNT nativamente (calcular_cvkm.py atualizado)
"""

from __future__ import annotations

import json
import logging
import os
import pickle
import sys
import warnings
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Configuração de logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Garante que PARAMETROS.py seja encontrado ao executar de qualquer CWD
# ---------------------------------------------------------------------------
_SRC_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _SRC_DIR)

from PARAMETROS import LINHAS_ALVO, TAXA_PASSO_MINUTOS  # noqa: E402

# ---------------------------------------------------------------------------
# Constantes de configuração
# ---------------------------------------------------------------------------

# ADR (pendente): ±20 min de tolerância para nearest-match Ciclo_ID ↔ viagem real.
TOLERANCIA_MATCH_MIN: float = 20.0

# cvkm_por_tipo.json usa chaves ABNT (MINIÔNIBUS, CONVENCIONAL, BRT PADRON, BRT ARTICULADO)
# desde a atualização de calcular_cvkm.py (backlog ADR 0020). Não há necessidade de mapeamento.

# Somente dias úteis no NSGA-II (ADR 0015: sábado/domingo metodologicamente inválidos)
DIAS_ATIVOS: list[str] = ["util"]



# =============================================================================
# Dataclasses — hierarquia de entrada do NSGA-II
# =============================================================================

@dataclass
class PEDData:
    """
    Dados de um Ponto de Embarque/Desembarque (PED) em um ciclo específico.

    Nota sobre 'sequencia_ped': é o ID topológico (PED_Origem no CSV de distâncias),
    podendo ter saltos não-sequenciais (ex: 1, 2, 3, 4, 9, 6). Não é posicional.
    """
    sequencia_ped: int        # ID topológico do PED (PED_Origem no CSV)
    embarques: float          # passageiros estimados (média histórica do dia típico)
    taxa_desembarque: float   # fração [0.0, 1.0] de passageiros que desembarcam
    distancia_prox_m: float   # distância até o próximo PED (m); 0.0 no terminal
    tempo_prox_seg: float     # tempo até o próximo PED (seg, dia útil); 0.0 no terminal


@dataclass
class CicloData:
    """
    Dados de um ciclo (Ida [+Volta]) do dia típico.

    'ciclo_id' é 1-indexed e alinha-se com a coluna Ciclo_ID do headways.csv.
    'tabela_mestre' = [PEDs_Ida]              para circulares (638_01, 3030_01);
                      [PEDs_Ida]+[PEDs_Volta] para lineares   (4802A_05, 8350_02).
    """
    ciclo_id: int                           # 1-indexed, alinhado com headways.csv
    hora_saida_min: float                   # Saida_PC1_Min (min desde meia-noite)
    faixa_horaria_key: str                  # truncado ao múltiplo de TAXA_PASSO_MINUTOS ('HH:MM')
    headway_min: float                      # headway em minutos até o próximo ciclo
    tabela_mestre: list[PEDData] = field(default_factory=list)


@dataclass
class LinhaData:
    """
    Dados de uma linha de ônibus para um tipo de dia.

    'dist_total_linha_m' = soma trechos Ida [+ Volta] — constante para todos os ciclos.
    'custo_por_tipo' = CV_km[tipo] × dist_total_linha_m / 1000  (R$/ciclo por tipo).
    """
    linha: str                              # ex: '638_01'
    rota_tipo: str                          # 'circular' | 'linear'
    dist_total_linha_m: float               # metros
    custo_por_tipo: dict[str, float]        # {'MINIÔNIBUS': R$, 'CONVENCIONAL': R$, ...}
    ciclos: list[CicloData] = field(default_factory=list)  # ordenado por Ciclo_ID


# =============================================================================
# Funções auxiliares
# =============================================================================

def _min_to_faixa_key(saida_min: float, passo: int = TAXA_PASSO_MINUTOS) -> str:
    """
    Converte minutos desde meia-noite para a chave 'HH:MM' truncada ao múltiplo
    de 'passo' (padrão: 10 min) — mesma lógica usada em taxas_desembarque.py.

    Suporta horários que cruzam meia-noite (horas >= 24 tratadas com módulo).

    Exemplos:
        260.14  →  '04:20'
        723.0   →  '12:00'
        1439.9  →  '23:50'
    """
    faixa_min = int(saida_min // passo) * passo
    horas, mins = divmod(faixa_min, 60)
    return f"{horas % 24:02d}:{mins:02d}"


def _build_trecho_chain(
    df_trechos: pd.DataFrame, rota: str
) -> list[tuple[int, int, float, float]]:
    """
    Constrói a cadeia topológica de trechos para a rota dada via percurso de grafo.

    Retorna lista de (PED_Origem, PED_Destino, Distancia_Trecho_m, Tempo_Seg_Util)
    na ordem de percurso (início → fim).

    PED IDs podem ter saltos não-sequenciais (ex: 1,2,3,4,9,6 em 3030_01).
    A cadeia é resolvida por percurso do grafo: nó-inicial = nó que nunca é destino.
    """
    sub = df_trechos[df_trechos["Rota"] == rota].copy()
    if sub.empty:
        return []

    origens = set(sub["PED_Origem"])
    destinos = set(sub["PED_Destino"])
    starts = origens - destinos  # nó que nunca é destino = início da cadeia

    if len(starts) == 1:
        start = list(starts)[0]
    else:
        warnings.warn(
            f"[{rota}] Início da cadeia ambíguo (starts={starts}). "
            "Usando ordem do arquivo como fallback.",
            RuntimeWarning,
            stacklevel=2,
        )
        records = sub[
            ["PED_Origem", "PED_Destino", "Distancia_Trecho_m", "Tempo_Seg_Util"]
        ].to_records(index=False)
        return [(int(r[0]), int(r[1]), float(r[2]), float(r[3])) for r in records]

    next_map = sub.set_index("PED_Origem")[
        ["PED_Destino", "Distancia_Trecho_m", "Tempo_Seg_Util"]
    ].to_dict("index")

    chain: list[tuple[int, int, float, float]] = []
    current = start
    visited: set[int] = set()
    while current in next_map and current not in visited:
        visited.add(current)
        r = next_map[current]
        dest = int(r["PED_Destino"])
        chain.append((
            current, dest,
            float(r["Distancia_Trecho_m"]),
            float(r["Tempo_Seg_Util"]),
        ))
        current = dest

    return chain


def _assign_ciclo_ids(
    emb: pd.DataFrame,
    hw: pd.DataFrame,
    tolerancia: float = TOLERANCIA_MATCH_MIN,
    tem_volta: bool = False,
) -> pd.DataFrame:
    """
    Atribui Ciclo_ID a cada linha do DataFrame de embarques via nearest-match vetorizado.

    Estratégia (ADR pendente — ±20 min):
      - SENTIDO='Ida'   → nearest(saida_min, Saida_PC1_Min)
      - SENTIDO='Volta' → nearest(saida_min, Saida_PC2_Min)  [apenas lineares]
      - Linhas com |diff| > tolerancia → descartadas (Ciclo_ID = -1)

    Vetorizado com NumPy para eficiência em DataFrames de ~100k+ linhas.
    """
    emb = emb.copy()
    saida_dt = pd.to_datetime(emb["SAIDA"])
    emb["saida_min"] = (
        saida_dt.dt.hour * 60.0
        + saida_dt.dt.minute
        + saida_dt.dt.second / 60.0
    )
    emb["Ciclo_ID"] = -1

    ciclo_ids_arr = hw["Ciclo_ID"].values
    pc1_vals = hw["Saida_PC1_Min"].values

    def _nearest(saida_vals: np.ndarray, ref_vals: np.ndarray) -> np.ndarray:
        """Nearest-match vetorizado; retorna -1 onde |diff| > tolerancia."""
        diffs = np.abs(saida_vals[:, None] - ref_vals[None, :])  # (M, N_ciclos)
        best_idx = np.argmin(diffs, axis=1)                       # (M,)
        best_diff = diffs[np.arange(len(best_idx)), best_idx]     # (M,)
        return np.where(best_diff <= tolerancia, ciclo_ids_arr[best_idx], -1)

    # Ida
    ida_mask = emb["SENTIDO"] == "Ida"
    if ida_mask.any():
        emb.loc[ida_mask, "Ciclo_ID"] = _nearest(
            emb.loc[ida_mask, "saida_min"].values, pc1_vals
        )

    # Volta — somente lineares (Saida_PC2_Min preenchida)
    volta_mask = emb["SENTIDO"] == "Volta"
    if volta_mask.any() and tem_volta:
        pc2_vals = hw["Saida_PC2_Min"].values
        emb.loc[volta_mask, "Ciclo_ID"] = _nearest(
            emb.loc[volta_mask, "saida_min"].values, pc2_vals
        )

    n_desc = (emb["Ciclo_ID"] == -1).sum()
    if n_desc > 0:
        log.warning(
            f"    nearest-match: {n_desc}/{len(emb)} linhas descartadas "
            f"(|diff| > {tolerancia} min)"
        )

    return emb[emb["Ciclo_ID"] != -1].copy()


def _build_dia_tipico(emb: pd.DataFrame) -> dict[tuple[int, str, int], float]:
    """
    Constrói o dia típico: média de Embarques_Rateados por (Ciclo_ID, SENTIDO, Sequencia_PED)
    sobre todos os dias históricos do período.

    Retorna {(ciclo_id, sentido, seq_ped): embarques_medios}.
    """
    agg = (
        emb.groupby(["Ciclo_ID", "SENTIDO", "Sequencia_PED"])["Embarques_Rateados"]
        .mean()
        .reset_index()
    )
    return {
        (int(r.Ciclo_ID), r.SENTIDO, int(r.Sequencia_PED)): float(r.Embarques_Rateados)
        for r in agg.itertuples(index=False)
    }


def _build_taxas_dict(df_taxas: pd.DataFrame) -> dict[tuple[str, str, int], float]:
    """
    Constrói {(faixa_key, rota, seq_ped): taxa}.
    Normaliza o nome de coluna 'Sequencia do PED' (com espaço).
    """
    df = df_taxas.rename(columns={"Sequencia do PED": "Sequencia_PED"})
    return {
        (r.Faixa_Horaria, r.Rota, int(r.Sequencia_PED)): float(r.Taxa_Desembarque)
        for r in df.itertuples(index=False)
    }


def _lookup_taxa(
    taxas_dict: dict[tuple[str, str, int], float],
    faixa_key: str,
    rota: str,
    seq_ped: int,
    faixas_sorted: list[str],
) -> float:
    """
    Busca taxa de desembarque com fallback em cascata:
      1. Lookup exato por (faixa_key, rota, seq_ped).
      2. Faixa mais próxima disponível para (rota, seq_ped).
      3. Retorna 0.0 — ciclo fora da cobertura horária das taxas.
    """
    if (faixa_key, rota, seq_ped) in taxas_dict:
        return taxas_dict[(faixa_key, rota, seq_ped)]

    faixas_ped = [f for f in faixas_sorted if (f, rota, seq_ped) in taxas_dict]
    if faixas_ped:
        def _fm(f: str) -> int:
            h, m = map(int, f.split(":"))
            return h * 60 + m
        ref = _fm(faixa_key)
        nearest = min(faixas_ped, key=lambda f: abs(_fm(f) - ref))
        return taxas_dict[(nearest, rota, seq_ped)]

    return 0.0


# =============================================================================
# Montagem por linha
# =============================================================================

def montar_linha(linha: str, base_intermed: str, cvkm: dict) -> LinhaData:
    """
    Monta a estrutura completa de uma linha para o dia típico útil.

    Parâmetros
    ----------
    linha       : código da linha, ex: '638_01'
    base_intermed : caminho para data/02_intermed/linha_linha/
    cvkm        : conteúdo de cvkm_por_tipo.json
    """
    log.info(f"  Processando linha [{linha}]...")

    # [1.1] Headways
    hw = pd.read_csv(
        os.path.join(base_intermed, "headways", f"{linha}.csv"), sep=";"
    )
    tem_volta = not hw["Saida_PC2_Min"].isna().all()
    rota_tipo = "linear" if tem_volta else "circular"
    log.info(f"    rota_tipo={rota_tipo} | {len(hw)} ciclos no headways")

    # [1.2] Embarques → Dia típico
    emb_raw = pd.read_csv(
        os.path.join(base_intermed, "embarques_rateados", linha, "util.csv"), sep=";"
    )
    emb = _assign_ciclo_ids(emb_raw, hw, tem_volta=tem_volta)
    dia_tipico = _build_dia_tipico(emb)
    log.info(
        f"    dia típico: {emb_raw.shape[0]} linhas brutas "
        f"→ {len(dia_tipico)} entradas (Ciclo_ID, SENTIDO, PED)"
    )

    # [1.3] Taxas de desembarque
    df_taxas = pd.read_csv(
        os.path.join(base_intermed, "taxas_desembarque", linha, "util.csv"), sep=";"
    )
    taxas_dict = _build_taxas_dict(df_taxas)
    faixas_sorted = sorted(
        df_taxas["Faixa_Horaria"].unique().tolist(),
        key=lambda f: int(f.split(":")[0]) * 60 + int(f.split(":")[1]),
    )

    # [1.4] Distâncias + tempos (tempos_por_ponto é superconjunto de distancias_pontos)
    df_trechos = pd.read_csv(
        os.path.join(base_intermed, "tempos_por_ponto", f"{linha}.csv"), sep=";"
    )
    chain_ida = _build_trecho_chain(df_trechos, "Pc1->Pc2")
    chain_volta = (
        _build_trecho_chain(df_trechos, "Pc2->Pc1") if rota_tipo == "linear" else []
    )

    dist_total_ida = sum(t[2] for t in chain_ida)
    dist_total_volta = sum(t[2] for t in chain_volta)
    dist_total_linha_m = dist_total_ida + dist_total_volta
    log.info(
        f"    dist_total={dist_total_linha_m:.1f} m  "
        f"(ida={dist_total_ida:.1f} + volta={dist_total_volta:.1f})"
    )

    # [1.5] Custo por tipo — pré-calculado, constante para todos os ciclos
    # CustoTotal[tipo] = CV_km[tipo] × dist_total_linha_m / 1000
    # cvkm.keys() já são nomes ABNT desde a atualização de calcular_cvkm.py (ADR 0020)
    custo_por_tipo: dict[str, float] = {
        nome_abnt: round(info["CV_km"] * dist_total_linha_m / 1000.0, 4)
        for nome_abnt, info in cvkm.items()
    }

    # [1.7] Montagem dos ciclos
    def _build_peds(
        chain: list[tuple[int, int, float, float]],
        ciclo_id: int,
        sentido: str,
        rota_str: str,
        faixa_key: str,
    ) -> list[PEDData]:
        """
        Monta a lista de PEDData para um sentido (Ida ou Volta).

        Para o último trecho (PED_orig → PED_dest):
          - PED_orig: dados normais com (dist_m, tempo_s) do trecho
          - PED_dest (terminal): taxa=1.0, dist=0.0, tempo=0.0  [ADR Risco 7]
        """
        peds: list[PEDData] = []
        n = len(chain)
        for idx, (ped_orig, ped_dest, dist_m, tempo_s) in enumerate(chain):
            seq = int(ped_orig)
            embarques = dia_tipico.get((ciclo_id, sentido, seq), 0.0)
            taxa = _lookup_taxa(taxas_dict, faixa_key, rota_str, seq, faixas_sorted)
            peds.append(PEDData(
                sequencia_ped=seq,
                embarques=embarques,
                taxa_desembarque=taxa,
                distancia_prox_m=float(dist_m),
                tempo_prox_seg=float(tempo_s),
            ))
            if idx == n - 1:
                # Nó terminal — último PED da rota
                seq_t = int(ped_dest)
                emb_t = dia_tipico.get((ciclo_id, sentido, seq_t), 0.0)
                peds.append(PEDData(
                    sequencia_ped=seq_t,
                    embarques=emb_t,
                    taxa_desembarque=1.0,   # força esvaziamento no terminal (ADR Risco 7)
                    distancia_prox_m=0.0,
                    tempo_prox_seg=0.0,
                ))
        return peds

    ciclos: list[CicloData] = []
    for _, hw_row in hw.iterrows():
        ciclo_id = int(hw_row["Ciclo_ID"])
        hora_saida_min = float(hw_row["Saida_PC1_Min"])
        faixa_key_ida = _min_to_faixa_key(hora_saida_min)
        headway_min = float(hw_row["Headway_Min"])

        tabela: list[PEDData] = []

        # Ida (sempre presente)
        tabela += _build_peds(
            chain_ida, ciclo_id, "Ida", "Pc1->Pc2", faixa_key_ida
        )

        # Volta — somente lineares; faixa derivada de Saida_PC2_Min
        if chain_volta:
            saida_pc2 = float(hw_row["Saida_PC2_Min"])
            faixa_key_volta = _min_to_faixa_key(saida_pc2)
            tabela += _build_peds(
                chain_volta, ciclo_id, "Volta", "Pc2->Pc1", faixa_key_volta
            )

        ciclos.append(CicloData(
            ciclo_id=ciclo_id,
            hora_saida_min=hora_saida_min,
            faixa_horaria_key=faixa_key_ida,
            headway_min=headway_min,
            tabela_mestre=tabela,
        ))

    ciclos.sort(key=lambda c: c.ciclo_id)
    log.info(
        f"    {len(ciclos)} ciclos montados | "
        f"{len(ciclos[0].tabela_mestre)} PEDs/ciclo"
    )

    return LinhaData(
        linha=linha,
        rota_tipo=rota_tipo,
        dist_total_linha_m=dist_total_linha_m,
        custo_por_tipo=custo_por_tipo,
        ciclos=ciclos,
    )


# =============================================================================
# Validação e relatório de sanidade
# =============================================================================

def _validar_e_relatar(estrutura: dict) -> None:
    """
    Imprime relatório de sanidade pós-montagem.
    Emite aviso para ciclos sem embarques (cobertura histórica insuficiente).
    """
    log.info("\n" + "=" * 62)
    log.info("RELATÓRIO DE SANIDADE — estrutura_nsga2.pkl")
    log.info("=" * 62)

    for tipo_dia, linhas_dict in estrutura.items():
        log.info(f"\nTipo de dia: [{tipo_dia}]")
        for lid, ld in linhas_dict.items():
            total_emb = sum(
                p.embarques for c in ld.ciclos for p in c.tabela_mestre
            )
            n_peds = len(ld.ciclos[0].tabela_mestre) if ld.ciclos else 0
            log.info(
                f"  {lid:12s} | {ld.rota_tipo:8s} | {len(ld.ciclos):3d} ciclos | "
                f"{n_peds:3d} PEDs/ciclo | "
                f"dist={ld.dist_total_linha_m/1000:.2f} km | "
                f"emb_total={total_emb:.1f} pass"
            )
            log.info(
                f"    custo_por_tipo: "
                + str({k: f"R${v:.2f}" for k, v in ld.custo_por_tipo.items()})
            )
            vazios = [
                c.ciclo_id
                for c in ld.ciclos
                if sum(p.embarques for p in c.tabela_mestre) == 0.0
            ]
            if vazios:
                log.warning(
                    f"    [{lid}] {len(vazios)} ciclos sem embarques históricos "
                    f"(IDs: {vazios[:10]}{'...' if len(vazios) > 10 else ''}). "
                    "Provável cobertura insuficiente no período — verificar."
                )

    log.info("=" * 62)


# =============================================================================
# Entrypoint
# =============================================================================

def main() -> None:
    _script_dir = os.path.dirname(os.path.abspath(__file__))
    _base = os.path.normpath(os.path.join(_script_dir, ".."))

    BASE_INTERMED = os.path.join(_base, "data", "02_intermed", "linha_linha")
    OUTPUT_PATH = os.path.join(_base, "data", "03_processed", "estrutura_nsga2.pkl")
    CVKM_PATH = os.path.join(_base, "data", "02_intermed", "geral", "cvkm_por_tipo.json")

    log.info("=" * 62)
    log.info("montar_estrutura_entrada.py — início")
    log.info(f"  Linhas alvo  : {LINHAS_ALVO}")
    log.info(f"  Dias ativos  : {DIAS_ATIVOS}")
    log.info(f"  Tolerância   : ±{TOLERANCIA_MATCH_MIN} min (nearest-match Ciclo_ID)")
    log.info(f"  Saída        : {OUTPUT_PATH}")
    log.info("=" * 62)

    with open(CVKM_PATH, encoding="utf-8") as f:
        cvkm = json.load(f)
    log.info(f"CV_km carregado: { {k: v['CV_km'] for k, v in cvkm.items()} }")

    FROTA_PATH = os.path.join(_base, "data", "02_intermed", "geral", "parametros_frota.json")
    with open(FROTA_PATH, encoding="utf-8") as f:
        frota = json.load(f)
    log.info("Parâmetros de frota carregados.")

    estrutura_dias: dict = {}
    for tipo_dia in DIAS_ATIVOS:
        log.info(f"\nMontando tipo_dia='{tipo_dia}'...")
        estrutura_dias[tipo_dia] = {}
        for linha in LINHAS_ALVO:
            try:
                estrutura_dias[tipo_dia][linha] = montar_linha(
                    linha=linha,
                    base_intermed=BASE_INTERMED,
                    cvkm=cvkm,
                )
            except FileNotFoundError as exc:
                log.error(f"  ARQUIVO NÃO ENCONTRADO para [{linha}]: {exc}")
                raise
            except Exception as exc:
                log.error(f"  ERRO ao processar linha [{linha}]: {exc}")
                raise

    _validar_e_relatar(estrutura_dias)

    estrutura_final = {
        "dias": estrutura_dias,
        "parametros_frota": frota
    }

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "wb") as f:
        pickle.dump(estrutura_final, f, protocol=pickle.HIGHEST_PROTOCOL)

    kb = os.path.getsize(OUTPUT_PATH) / 1024
    log.info(f"\n✓ Arquivo salvo: {OUTPUT_PATH}  ({kb:.1f} KB)")
    log.info("montar_estrutura_entrada.py — concluído.")


if __name__ == "__main__":
    main()
