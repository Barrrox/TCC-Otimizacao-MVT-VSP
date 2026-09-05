"""
visualizacao.py
---------------
Geração de gráficos para análise dos resultados do NSGA-II.

Gráficos produzidos por linha:
    1. plot_pareto_front.png  — Frente de Pareto no espaço de objetivos (f1 x f2),
                                 comparando soluções encontradas com o baseline real.
    2. plot_convergence_hv.png — Evolução do Hypervolume (HV) por geração,
                                  indicador de convergência quando não há frente verdadeira.
    3. plot_objectives_evol.png — Evolução de Ideal, Nadir e Médias de f1/f2 por geração.

Nota de Customização (TODO):
    - Estilos, paletas e labels dos gráficos serão parametrizados via config futura.
    - O ponto de referência do HV (nadir_ref) é calculado automaticamente com margem.
"""

import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

from pymoo.indicators.hv import HV


# ── Constantes de estilo ────────────────────────────────────────────────────
LABEL_TIPO = {0: "Mini", 1: "Convencional", 2: "Padron", 3: "Articulado"}
COR_PARETO   = "#2196F3"   # azul
COR_BASELINE = "#F44336"   # vermelho
COR_KNEE     = "#FF9800"   # laranja
COR_HV       = "#4CAF50"   # verde
COR_IDEAL    = "#9C27B0"   # roxo
COR_NADIR    = "#795548"   # marrom
COR_MEDIA    = "#607D8B"   # cinza-azul


def _formatar_eixos_financeiros(ax, eixo="y"):
    """Aplica formato R$ mm/MM nos eixos de custo para legibilidade."""
    fmt = ticker.FuncFormatter(lambda x, _: f"R${x/1000:.1f}k")
    if eixo == "y":
        ax.yaxis.set_major_formatter(fmt)
    else:
        ax.xaxis.set_major_formatter(fmt)


def plot_pareto_front(
    dir_linha: str,
    F: np.ndarray,
    f_baseline: tuple[float, float],
    f_knee: tuple[float, float] | None = None,
    titulo: str = "Frente de Pareto"
) -> None:
    """
    Plota a Frente de Pareto (f1 x f2) com o ponto baseline e o Knee Point.

    Eixo X: f1 — Custo Operacional (R$)
    Eixo Y: f2 — Desconforto (passageiro-segundo percebido)

    Args:
        dir_linha (str):               Diretório de output da linha.
        F (np.ndarray):                Matriz [n_sol x 2] com f1, f2 da fronteira.
        f_baseline (tuple[float,float]): (f1, f2) da solução baseline.
        f_knee (tuple[float,float]):   (f1, f2) do Knee Point (opcional).
        titulo (str):                  Título do gráfico.
    """
    fig, ax = plt.subplots(figsize=(9, 6))

    # Soluções da Frente de Pareto
    ax.scatter(F[:, 0], F[:, 1],
               color=COR_PARETO, s=60, zorder=3,
               label="Frente de Pareto (NSGA-II)", alpha=0.85)

    # Linha conectando a fronteira (ordenada por f1)
    idx_sort = np.argsort(F[:, 0])
    ax.plot(F[idx_sort, 0], F[idx_sort, 1],
            color=COR_PARETO, linewidth=1.2, alpha=0.5, zorder=2)

    # Ponto Baseline (real)
    ax.scatter(*f_baseline,
               color=COR_BASELINE, s=120, marker="*", zorder=5,
               label=f"Baseline real  (f1={f_baseline[0]/1000:.1f}k, f2={f_baseline[1]:.0f})")

    # Knee Point
    if f_knee is not None:
        ax.scatter(*f_knee,
                   color=COR_KNEE, s=120, marker="D", zorder=5,
                   label=f"Knee Point  (f1={f_knee[0]/1000:.1f}k, f2={f_knee[1]:.0f})")

    _formatar_eixos_financeiros(ax, eixo="x")
    ax.set_xlabel("f₁ — Custo Operacional (R$)", fontsize=11)
    ax.set_ylabel("f₂ — Desconforto (pass·seg percebido)", fontsize=11)
    ax.set_title(titulo, fontsize=13, fontweight="bold")
    ax.legend(fontsize=9)
    ax.grid(True, linestyle="--", alpha=0.4)
    fig.tight_layout()

    caminho = os.path.join(dir_linha, "plot_pareto_front.png")
    fig.savefig(caminho, dpi=150)
    plt.close(fig)
    print(f"  [Plot] Pareto Front salvo: {caminho}")


def plot_convergence_hv(
    dir_linha: str,
    history: list,
    nadir_ref: np.ndarray | None = None,
    titulo: str = "Convergência — Hypervolume"
) -> list[float]:
    """
    Calcula e plota o Hypervolume (HV) ao longo das gerações.

    O HV cresce monotonicamente quando o NSGA-II encontra soluções melhores.
    Uma curva estabilizada indica convergência.

    O ponto de referência (nadir_ref) é calculado com +10% do pior Nadir
    encontrado ao longo de toda a run, garantindo que sempre é dominado
    por todas as soluções.

    Args:
        dir_linha (str):    Diretório de output da linha.
        history (list):     Lista de resultados históricos (de save_history=True).
        nadir_ref (np.ndarray): Ponto de referência externo (opcional).
        titulo (str):       Título do gráfico.

    Returns:
        list[float]: Valores de HV por geração.
    """
    # Coleta todos os F das gerações para determinar o ponto de referência
    todos_F = [gen.opt.get("F") for gen in history if gen.opt is not None]

    if nadir_ref is None:
        nadir_global = np.max(np.vstack(todos_F), axis=0)
        nadir_ref = nadir_global * 1.10   # margem de 10%

    ind = HV(ref_point=nadir_ref)
    hv_values = [float(ind(F)) for F in todos_F]
    geracoes = list(range(1, len(hv_values) + 1))

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(geracoes, hv_values, color=COR_HV, linewidth=2, marker="o",
            markersize=3, label="Hypervolume (HV)")
    ax.fill_between(geracoes, hv_values, alpha=0.15, color=COR_HV)

    ax.set_xlabel("Geração", fontsize=11)
    ax.set_ylabel("Hypervolume", fontsize=11)
    ax.set_title(titulo, fontsize=13, fontweight="bold")
    ax.legend(fontsize=9)
    ax.grid(True, linestyle="--", alpha=0.4)
    fig.tight_layout()

    caminho = os.path.join(dir_linha, "plot_convergence_hv.png")
    fig.savefig(caminho, dpi=150)
    plt.close(fig)
    print(f"  [Plot] Convergência (HV) salva: {caminho}")

    return hv_values


def plot_objectives_evol(
    dir_linha: str,
    history: list,
    titulo: str = "Evolução dos Objetivos por Geração"
) -> None:
    """
    Plota a evolução de Ideal, Nadir e Médias de f1 e f2 por geração.

    Dois sub-gráficos:
        Esquerdo: evolução em f1 (Custo)
        Direito:  evolução em f2 (Desconforto)

    Args:
        dir_linha (str): Diretório de output da linha.
        history (list):  Lista de resultados históricos (de save_history=True).
        titulo (str):    Título geral do gráfico.
    """
    geracoes, ideal_f1, ideal_f2, nadir_f1, nadir_f2, media_f1, media_f2 = (
        [], [], [], [], [], [], []
    )

    for g, gen in enumerate(history, start=1):
        F = gen.opt.get("F")
        if F is None or len(F) == 0:
            continue
        geracoes.append(g)
        ideal_f1.append(F[:, 0].min())
        ideal_f2.append(F[:, 1].min())
        nadir_f1.append(F[:, 0].max())
        nadir_f2.append(F[:, 1].max())
        media_f1.append(F[:, 0].mean())
        media_f2.append(F[:, 1].mean())

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle(titulo, fontsize=13, fontweight="bold")

    # ── f1 (Custo) ──────────────────────────────────────────────────────────
    ax1.plot(geracoes, ideal_f1, color=COR_IDEAL, linewidth=2,  label="Ideal f₁")
    ax1.plot(geracoes, nadir_f1, color=COR_NADIR,  linewidth=2,  label="Nadir f₁")
    ax1.plot(geracoes, media_f1, color=COR_MEDIA,  linewidth=1.5, linestyle="--", label="Média f₁")
    ax1.fill_between(geracoes, ideal_f1, nadir_f1, alpha=0.10, color=COR_MEDIA)
    _formatar_eixos_financeiros(ax1, eixo="y")
    ax1.set_xlabel("Geração", fontsize=10)
    ax1.set_ylabel("f₁ — Custo (R$)", fontsize=10)
    ax1.set_title("Custo Operacional", fontsize=11)
    ax1.legend(fontsize=9)
    ax1.grid(True, linestyle="--", alpha=0.4)

    # ── f2 (Desconforto) ─────────────────────────────────────────────────────
    ax2.plot(geracoes, ideal_f2, color=COR_IDEAL, linewidth=2,  label="Ideal f₂")
    ax2.plot(geracoes, nadir_f2, color=COR_NADIR,  linewidth=2,  label="Nadir f₂")
    ax2.plot(geracoes, media_f2, color=COR_MEDIA,  linewidth=1.5, linestyle="--", label="Média f₂")
    ax2.fill_between(geracoes, ideal_f2, nadir_f2, alpha=0.10, color=COR_MEDIA)
    ax2.set_xlabel("Geração", fontsize=10)
    ax2.set_ylabel("f₂ — Desconforto (pass·seg)", fontsize=10)
    ax2.set_title("Desconforto dos Passageiros", fontsize=11)
    ax2.legend(fontsize=9)
    ax2.grid(True, linestyle="--", alpha=0.4)

    fig.tight_layout()
    caminho = os.path.join(dir_linha, "plot_objectives_evol.png")
    fig.savefig(caminho, dpi=150)
    plt.close(fig)
    print(f"  [Plot] Evolução de objetivos salva: {caminho}")
