"""
validar_convergencia.py
-----------------------
Prova de Convergência do NSGA-II a partir do history.npz de uma run.

Lê `otimizacao/out/<timestamp>/<linha>/history.npz` (por padrão, a run mais recente
que contenha o arquivo) e, para cada linha, gera:
    - convergencia_<linha>.png : min f1, min f2 e Hypervolume normalizado por geração
    - relatorio_convergencia.md : valores finais e variação relativa nas últimas gerações

Uso:
    python validacao/03_convergencia/validar_convergencia.py [timestamp_da_run]

Critério: inspeção visual das curvas. As variações numéricas do relatório são apenas
informativas (não há aprovação/reprovação automática).

Hypervolume: calculado sobre a frente não-dominada de cada geração (F_opt_i),
com objetivos normalizados em [0, 1] usando ideal/nadir globais da run
(ideal = mínimo de F em todas as gerações, nadir = máximo) e ponto de referência (1.1, 1.1).
Assim a curva é comparável entre gerações e entre linhas.
"""

import os
import sys
import json

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pymoo.indicators.hv import HV

AQUI = os.path.dirname(os.path.abspath(__file__))
OTIMIZACAO_DIR = os.path.abspath(os.path.join(AQUI, "..", "..", "otimizacao"))
OUT_DIR = os.path.join(OTIMIZACAO_DIR, "out")

JANELA_FINAL = 15  # mesma janela de paciência (PERIOD) do early stop; apenas informativa


def localizar_run(timestamp=None):
    if timestamp:
        return os.path.join(OUT_DIR, timestamp)
    runs = sorted(
        d for d in os.listdir(OUT_DIR)
        if os.path.isdir(os.path.join(OUT_DIR, d))
        and any(os.path.exists(os.path.join(OUT_DIR, d, l, "history.npz"))
                for l in os.listdir(os.path.join(OUT_DIR, d))
                if os.path.isdir(os.path.join(OUT_DIR, d, l)))
    )
    if not runs:
        raise FileNotFoundError(f"Nenhuma run com history.npz em {OUT_DIR}")
    return os.path.join(OUT_DIR, runs[-1])


def carregar_metricas(caminho_npz):
    d = np.load(caminho_npz)
    n_gen = int(d["n_gen"])
    n_eval = d["n_eval"]

    pop_F = [d[f"F_{i}"] for i in range(n_gen)]
    opt_F = [d[f"F_opt_{i}"] for i in range(n_gen)]

    todos = np.vstack(pop_F)
    ideal = todos.min(axis=0)
    nadir = todos.max(axis=0)
    escala = np.where(nadir - ideal > 0, nadir - ideal, 1.0)

    indicador = HV(ref_point=np.array([1.1, 1.1]))
    hv = np.array([indicador((F - ideal) / escala) for F in opt_F])

    min_f1 = np.array([F[:, 0].min() for F in pop_F])
    min_f2 = np.array([F[:, 1].min() for F in pop_F])
    tam_frente = np.array([len(F) for F in opt_F])

    return {"n_gen": n_gen, "n_eval": n_eval, "min_f1": min_f1, "min_f2": min_f2,
            "hv": hv, "tam_frente": tam_frente, "pop": len(pop_F[0])}


def variacao_relativa_final(serie, janela=JANELA_FINAL):
    """Variação relativa (%) entre o início da janela final e o último valor."""
    if len(serie) <= janela:
        return float("nan")
    ref = serie[-janela - 1]
    return 100.0 * (serie[-1] - ref) / abs(ref) if ref != 0 else float("nan")


def geracao_de_estabilizacao(serie, tol=0.0025):
    """Primeira geração (1-indexada) a partir da qual a série fica a menos de `tol` do valor final."""
    final = serie[-1]
    if final == 0:
        return len(serie)
    fora = np.where(np.abs(serie - final) / abs(final) > tol)[0]
    return int(fora[-1] + 2) if len(fora) else 1


def plotar(linha, m, run_nome):
    geracoes = np.arange(1, m["n_gen"] + 1)
    fig, eixos = plt.subplots(1, 3, figsize=(16, 4.5))

    series = [
        (m["min_f1"], "Menor custo na população (f1, R$)", "tab:blue"),
        (m["min_f2"], "Menor desconforto na população (f2, pass·s)", "tab:red"),
        (m["hv"], "Hipervolume normalizado da frente", "tab:green"),
    ]
    for ax, (y, rotulo, cor) in zip(eixos, series):
        ax.plot(geracoes, y, color=cor, linewidth=1.8)
        ax.set_xlabel("Geração")
        ax.set_ylabel(rotulo)
        ax.grid(True, alpha=0.3)

    fig.suptitle(f"Prova de Convergência — Linha {linha} (run {run_nome}, pop {m['pop']}, {m['n_gen']} gerações)")
    fig.tight_layout()
    caminho = os.path.join(AQUI, f"convergencia_{linha}.png")
    fig.savefig(caminho, dpi=150)
    plt.close(fig)
    return caminho


def main():
    timestamp = sys.argv[1] if len(sys.argv) > 1 else None
    run_dir = localizar_run(timestamp)
    run_nome = os.path.basename(run_dir)

    metadata = {}
    caminho_meta = os.path.join(run_dir, "metadata.json")
    if os.path.exists(caminho_meta):
        with open(caminho_meta, encoding="utf-8") as f:
            metadata = json.load(f)

    linhas = sorted(d for d in os.listdir(run_dir)
                    if os.path.exists(os.path.join(run_dir, d, "history.npz")))

    linhas_md = [
        "# Relatório de Convergência (NSGA-II)",
        "",
        f"- Run analisada: `{run_nome}`",
        f"- Hiperparâmetros (metadata): pop_size={metadata.get('pop_size')}, n_gen máx={metadata.get('n_gen')}",
        f"- Variação relativa calculada nas últimas {JANELA_FINAL} gerações (informativa; critério da prova = inspeção visual).",
        "- Geração de estabilização = primeira geração a partir da qual a métrica permanece a ≤ 0,25% do valor final.",
        "",
        "| Linha | Gerações | Avaliações | min f1 final | min f2 final | HV final | Δ% f1 (últ. janela) | Δ% f2 (últ. janela) | Δ% HV (últ. janela) | Estab. f1 | Estab. f2 | Estab. HV | Tam. frente |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]

    for linha in linhas:
        m = carregar_metricas(os.path.join(run_dir, linha, "history.npz"))
        png = plotar(linha, m, run_nome)
        print(f"[{linha}] {m['n_gen']} gerações -> {png}")

        linhas_md.append(
            f"| {linha} | {m['n_gen']} | {int(m['n_eval'][-1])} "
            f"| {m['min_f1'][-1]:.2f} | {m['min_f2'][-1]:.4e} | {m['hv'][-1]:.4f} "
            f"| {variacao_relativa_final(m['min_f1']):+.3f} "
            f"| {variacao_relativa_final(m['min_f2']):+.3f} "
            f"| {variacao_relativa_final(m['hv']):+.3f} "
            f"| {geracao_de_estabilizacao(m['min_f1'])} "
            f"| {geracao_de_estabilizacao(m['min_f2'])} "
            f"| {geracao_de_estabilizacao(m['hv'])} "
            f"| {int(m['tam_frente'][-1])} |"
        )

    linhas_md += [
        "",
        "## Gráficos",
        "",
        *[f"- `convergencia_{l}.png`" for l in linhas],
        "",
    ]

    with open(os.path.join(AQUI, "relatorio_convergencia.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(linhas_md))
    print("Relatório salvo em validacao/03_convergencia/relatorio_convergencia.md")


if __name__ == "__main__":
    main()
