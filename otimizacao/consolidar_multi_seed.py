"""
consolidar_multi_seed.py
------------------------
Consolida as execuções independentes geradas por `rodar_multi_seed.py`.
Só lê arquivos já gravados (resumo.json / raw_data.csv); não reexecuta o NSGA-II.

Entradas (por run multi-seed):
    seed_XX/<linha>/resumo.json, seed_XX/<linha>/raw_data.csv

Saídas (na própria pasta da run):
    consolidado_por_execucao.csv  — 1 linha por (linha, seed)
    consolidado_estatistico.csv   — por linha: média e desvio-padrão (amostral, ddof=1)
    consolidado_estatistico.md    — mesma tabela em Markdown
    sobreposicao_pareto_<linha>.png — frentes de Pareto das N seeds sobrepostas

Estatísticas: calculadas SOBRE AS N EXECUÇÕES. Cada execução contribui com um escalar por
métrica (f1_min, f1_max, f2_min, f2_max, gerações, tempo, HV com referência comum), e a
tabela reporta média ± desvio-padrão desses N escalares.

Uso:
    python otimizacao/consolidar_multi_seed.py                 # run mais recente
    python otimizacao/consolidar_multi_seed.py --run-dir <pasta>
"""

import argparse
import json
import os
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from pymoo.indicators.hv import HV

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
for _p in (RAIZ, AQUI, os.path.join(AQUI, "src")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from src.PARAMETROS import SEED_REFERENCIA
from src.visualizacao import (COR_BASELINE, FS_LABEL, FS_TICK, FIGSIZE_PARETO,
                              _formatar_eixos_financeiros)

OUT_MULTI = os.path.join(AQUI, "out_multi_seed")

METRICAS = [
    ("f1_min", "f₁ mín (R$)"), ("f1_max", "f₁ máx (R$)"),
    ("f2_min", "f₂ mín (pass·seg)"), ("f2_max", "f₂ máx (pass·seg)"),
    ("n_solucoes", "Nº soluções"), ("n_gen_executadas", "Gerações"),
    ("exec_time_s", "Tempo (s)"), ("hv_comum", "HV (ref. comum)"),
]


def _run_mais_recente() -> str:
    runs = sorted(d for d in os.listdir(OUT_MULTI)
                  if os.path.isdir(os.path.join(OUT_MULTI, d)))
    if not runs:
        raise FileNotFoundError(f"Nenhuma run em {OUT_MULTI}")
    return os.path.join(OUT_MULTI, runs[-1])


def _coletar(run_dir: str) -> dict[str, dict[int, dict]]:
    """Retorna {linha: {seed: resumo}} para tarefas concluídas."""
    dados: dict[str, dict[int, dict]] = {}
    for sd in sorted(os.listdir(run_dir)):
        if not sd.startswith("seed_"):
            continue
        for linha in sorted(os.listdir(os.path.join(run_dir, sd))):
            p = os.path.join(run_dir, sd, linha, "resumo.json")
            if os.path.exists(p):
                with open(p, encoding="utf-8") as f:
                    r = json.load(f)
                dados.setdefault(linha, {})[r["seed"]] = r
    return dados


def _carregar_F(run_dir: str, seed: int, linha: str) -> np.ndarray:
    df = pd.read_csv(os.path.join(run_dir, f"seed_{seed:02d}", linha, "raw_data.csv"))
    return df[["f1_custo", "f2_desconforto"]].to_numpy()


def _plot_sobreposicao(run_dir: str, linha: str, fronts: dict[int, np.ndarray],
                       f_baseline: tuple[float, float]) -> str:
    cmap = plt.get_cmap("tab10")
    fig, ax = plt.subplots(figsize=FIGSIZE_PARETO)
    for i, seed in enumerate(sorted(fronts)):
        F = fronts[seed][np.argsort(fronts[seed][:, 0])]
        ref = seed == SEED_REFERENCIA
        ax.plot(F[:, 0], F[:, 1], color=cmap(i % 10), linewidth=2.2 if ref else 1.2,
                alpha=1.0 if ref else 0.75, marker="o", markersize=3.5 if ref else 2.5,
                zorder=4 if ref else 3, label=f"Seed {seed}")
    ax.scatter(*f_baseline, color=COR_BASELINE, s=200, marker="*", zorder=6, label="Baseline")

    _formatar_eixos_financeiros(ax, eixo="x")
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, _: f"{y/1e6:.2f}M"))
    ax.set_xlabel("f₁ — Custo Operacional (R$)", fontsize=FS_LABEL)
    ax.set_ylabel("f₂ — Desconforto\n(milhões pass·seg percebidos)", fontsize=FS_LABEL)
    ax.tick_params(axis="both", labelsize=FS_TICK)
    ax.legend(fontsize=12, ncol=2)
    ax.grid(True, linestyle="--", alpha=0.4)
    fig.tight_layout()
    caminho = os.path.join(run_dir, f"sobreposicao_pareto_{linha}.png")
    fig.savefig(caminho, dpi=150)
    plt.close(fig)
    return caminho


def main():
    ap = argparse.ArgumentParser(description="Consolidação das execuções multi-seed")
    ap.add_argument("--run-dir", default=None)
    args = ap.parse_args()
    run_dir = os.path.abspath(args.run_dir) if args.run_dir else _run_mais_recente()
    print(f"Consolidando: {run_dir}")

    coletado = _coletar(run_dir)
    if not coletado:
        raise SystemExit("Nenhuma execução concluída (resumo.json) encontrada.")

    linhas_df = []
    for linha, por_seed in coletado.items():
        fronts = {s: _carregar_F(run_dir, s, linha) for s in por_seed}
        # HV com ponto de referência COMUM às N seeds (comparável entre execuções)
        ref = np.max(np.vstack(list(fronts.values())), axis=0) * 1.10
        hv = HV(ref_point=ref)
        for s, r in sorted(por_seed.items()):
            linhas_df.append({
                "linha": linha, "seed": s,
                **{k: r[k] for k in ("n_gen_executadas", "parou_por_early_stop", "exec_time_s",
                                     "n_solucoes", "f1_min", "f1_max", "f2_min", "f2_max")},
                "hv_comum": float(hv(fronts[s])),
            })
        baseline = next(iter(por_seed.values()))["f_baseline"]
        png = _plot_sobreposicao(run_dir, linha, fronts, tuple(baseline))
        print(f"  [Plot] {png}")

    por_exec = pd.DataFrame(linhas_df)
    por_exec.to_csv(os.path.join(run_dir, "consolidado_por_execucao.csv"), index=False)

    # Estatística por linha: média e desvio amostral (ddof=1) sobre as N execuções
    registros = []
    for linha, g in por_exec.groupby("linha", sort=False):
        reg = {"linha": linha, "n_execucoes": len(g),
               "n_early_stop": int(g["parou_por_early_stop"].sum())}
        for col, _ in METRICAS:
            reg[f"{col}_media"] = g[col].mean()
            reg[f"{col}_desvio"] = g[col].std(ddof=1) if len(g) > 1 else float("nan")
        registros.append(reg)
    est = pd.DataFrame(registros)
    est.to_csv(os.path.join(run_dir, "consolidado_estatistico.csv"), index=False)

    # Markdown
    linhas_md = ["# Consolidado Multi-Seed", "",
                 f"Run: `{os.path.basename(run_dir)}` — média ± desvio-padrão amostral (ddof=1) "
                 "sobre as execuções independentes.", ""]
    for _, r in est.iterrows():
        linhas_md += [f"## Linha `{r['linha']}` ({int(r['n_execucoes'])} execuções, "
                      f"{int(r['n_early_stop'])} com early stop)", "",
                      "| Métrica | Média | Desvio-padrão |", "|---|---|---|"]
        for col, rot in METRICAS:
            fmt = "{:,.1f}" if col in ("exec_time_s", "n_gen_executadas", "n_solucoes") \
                else "{:,.2f}" if col.startswith("f1") else "{:,.0f}" if col.startswith("f2") \
                else "{:,.0f}"
            linhas_md.append(f"| {rot} | {fmt.format(r[col + '_media'])} | "
                             f"{fmt.format(r[col + '_desvio'])} |")
        linhas_md.append("")
    with open(os.path.join(run_dir, "consolidado_estatistico.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(linhas_md))

    print("  Arquivos: consolidado_por_execucao.csv, consolidado_estatistico.csv/.md")


if __name__ == "__main__":
    main()
