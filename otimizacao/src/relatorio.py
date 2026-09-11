"""
relatorio.py
------------
Geração do relatório Markdown (report.md) para cada linha processada.

Conteúdo do relatório:
    - Cabeçalho com informações da run e da linha.
    - Tabela de métricas de convergência final (HV, n_soluções, tempo).
    - Seção comparativa com 3 representantes da Frente de Pareto:
        1. Solução de Menor Custo (extremo f1).
        2. Solução de Menor Desconforto (extremo f2).
        3. Knee Point — melhor equilíbrio entre f1 e f2 (pseudo-pesos).
    - Comparação de cada representante com o Baseline real.
    - Nota sobre o status do cromossomo base (proxy vs. real).
"""

import os
import numpy as np
from datetime import datetime

from src.baseline import LABEL_TIPO


def fmt_num(val: float, decimals: int = 2) -> str:
    """Formata número no padrão brasileiro: 13.001.094.002,28"""
    if decimals == 0:
        s = f"{int(round(val)):,}"
    else:
        s = f"{val:,.{decimals}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def _calcular_knee_point(F: np.ndarray) -> int:
    """
    Calcula o índice do Knee Point (cotovelo) da Frente de Pareto
    usando o método de pseudo-pesos utópicos.

    O Knee Point é a solução que maximiza o score (distância proporcional
    ao Ideal em ambos os objetivos simultaneamente), representando o melhor
    equilíbrio entre objetivos conflitantes.

    Args:
        F (np.ndarray): Matriz [n_sol x 2] com f1 e f2.

    Returns:
        int: Índice da solução Knee Point em F.
    """
    ideal = F.min(axis=0)
    nadir = F.max(axis=0)
    intervalo = nadir - ideal
    # Evita divisão por zero se todos os valores forem iguais
    intervalo = np.where(intervalo == 0, 1.0, intervalo)

    # Pseudo-peso: distância normalizada de cada solução ao ideal
    pesos = (F - ideal) / intervalo
    # Score = produto dos pseudo-pesos (maximiza equilíbrio)
    scores = np.prod(1 - pesos, axis=1)
    return int(np.argmax(scores))


def _montar_tabela_representantes(
    F: np.ndarray,
    X: np.ndarray,
    f_baseline: tuple[float, float]
) -> tuple[dict, dict, dict]:
    """
    Seleciona os 3 representantes da fronteira e retorna seus dados.

    Args:
        F (np.ndarray):              Matriz de objetivos [n_sol x 2].
        X (np.ndarray):              Matriz de cromossomos [n_sol x n_var].
        f_baseline (tuple):          (f1, f2) do baseline.

    Returns:
        tuple: (menor_custo, menor_desconforto, knee_point)
               Cada item é um dict com: idx, f1, f2, X, delta_f1, delta_f2.
    """
    idx_custo       = int(np.argmin(F[:, 0]))
    idx_desconforto = int(np.argmin(F[:, 1]))
    idx_knee        = _calcular_knee_point(F)

    def _construir(idx: int) -> dict:
        f1, f2 = float(F[idx, 0]), float(F[idx, 1])
        return {
            "idx": idx,
            "f1": f1,
            "f2": f2,
            "X": X[idx],
            "delta_f1": f1 - f_baseline[0],
            "delta_f2": f2 - f_baseline[1],
        }

    return _construir(idx_custo), _construir(idx_desconforto), _construir(idx_knee)


def _formatar_cromossomo(X: np.ndarray) -> str:
    """Converte array de tipos em string legível para o relatório Markdown."""
    partes = [f"{LABEL_TIPO[int(t)][0]}" for t in X]  # Inicial: M, C, P, A
    return " ".join(partes)


def _formatar_delta(delta: float, unidade: str = "R$") -> str:
    """Formata variação com sinal e unidade."""
    sinal = "+" if delta >= 0 else ""
    if unidade == "R$":
        return f"{sinal}R$ {fmt_num(delta, 2)}"
    return f"{sinal}{fmt_num(delta, 0)}"


def _sinal_emoji(delta: float, menor_e_melhor: bool = True) -> str:
    """Retorna emoji ✅ ou 🔴 conforme a direção da melhora."""
    melhora = delta < 0 if menor_e_melhor else delta > 0
    return "✅" if melhora else "🔴"


def gerar_relatorio(
    dir_linha: str,
    linha: str,
    timestamp_run: str,
    n_ciclos: int,
    F: np.ndarray,
    X: np.ndarray,
    f_baseline: tuple[float, float],
    hv_values: list[float],
    exec_time: float,
    info_baseline_str: str,
    pop_size: int,
    n_gen: int,
) -> None:
    """
    Gera o report.md para a linha com comparativo da Frente de Pareto vs Baseline.

    Args:
        dir_linha (str):        Diretório de output da linha.
        linha (str):            Identificador da linha.
        timestamp_run (str):    Timestamp de início da run.
        n_ciclos (int):         Número de ciclos (variáveis de decisão).
        F (np.ndarray):         Objetivos da Frente de Pareto [n_sol x 2].
        X (np.ndarray):         Cromossomos da Frente de Pareto [n_sol x n_var].
        f_baseline (tuple):     (f1, f2) do baseline.
        hv_values (list[float]):Evolução do HV por geração.
        exec_time (float):      Tempo de execução em segundos.
        info_baseline_str (str):Descrição do baseline (de baseline.info_baseline).
        pop_size (int):         Tamanho da população utilizado.
        n_gen (int):            Número de gerações utilizado.
    """
    mc, md, kp = _montar_tabela_representantes(F, X, f_baseline)
    hv_final = hv_values[-1] if hv_values else float("nan")
    n_sol = len(F)

    linhas_md = []
    w = linhas_md.append  # alias para brevidade

    # ── Cabeçalho ────────────────────────────────────────────────────────────
    w(f"# Relatório de Otimização — Linha `{linha}`\n")
    w(f"> Run: `{timestamp_run}` | Gerado automaticamente pelo pipeline NSGA-II\n")
    w("---\n")

    # ── Configuração ─────────────────────────────────────────────────────────
    w("## Configuração da Run\n")
    w("| Parâmetro | Valor |")
    w("|-----------|-------|")
    w(f"| Linha | `{linha}` |")
    w(f"| Nº de Ciclos | {n_ciclos} |")
    w(f"| Tamanho da População | {pop_size} |")
    w(f"| Número de Gerações | {n_gen} |")
    w(f"| Tempo de Execução | {fmt_num(exec_time, 1)}s |")
    w("")

    # ── Resumo da Fronteira ───────────────────────────────────────────────────
    w("## Resumo da Frente de Pareto Final\n")
    w("| Métrica | Valor |")
    w("|---------|-------|")
    w(f"| Soluções não-dominadas | {n_sol} |")
    w(f"| Hypervolume final (HV) | {fmt_num(hv_final, 2)} |")
    w(f"| f₁ mínimo (Custo) | R$ {fmt_num(F[:, 0].min(), 2)} |")
    w(f"| f₁ máximo (Custo) | R$ {fmt_num(F[:, 0].max(), 2)} |")
    w(f"| f₂ mínimo (Desconforto) | {fmt_num(F[:, 1].min(), 0)} pass·seg |")
    w(f"| f₂ máximo (Desconforto) | {fmt_num(F[:, 1].max(), 0)} pass·seg |")
    w("")

    # ── Baseline ─────────────────────────────────────────────────────────────
    w("## Linha de Base (Baseline Real)\n")
    w(f"| f₁ Custo Baseline | f₂ Desconforto Baseline |")
    w(f"|-------------------|-------------------------|")
    w(f"| R$ {fmt_num(f_baseline[0], 2)} | {fmt_num(f_baseline[1], 0)} pass·seg |")
    w("")
    w(f"> {info_baseline_str}\n")

    # ── 3 Representantes ──────────────────────────────────────────────────────
    w("## Comparativo: 3 Representantes da Frente de Pareto\n")
    w("> Legenda do cromossomo: **M**=Mini · **C**=Convencional · **P**=Padron · **A**=Articulado\n")

    for nome, sol in [("⬇️ Menor Custo", mc), ("😊 Menor Desconforto", md), ("🎯 Knee Point (Equilíbrio)", kp)]:
        w(f"### {nome}\n")
        w("| Objetivo | Valor NSGA-II | Baseline | Variação |")
        w("|----------|--------------|----------|----------|")
        w(
            f"| f₁ Custo | R$ {fmt_num(sol['f1'], 2)} | R$ {fmt_num(f_baseline[0], 2)} | "
            f"{_formatar_delta(sol['delta_f1'])} {_sinal_emoji(sol['delta_f1'])} |"
        )
        w(
            f"| f₂ Desconforto | {fmt_num(sol['f2'], 0)} pass·seg | {fmt_num(f_baseline[1], 0)} pass·seg | "
            f"{_formatar_delta(sol['delta_f2'], unidade='')} {_sinal_emoji(sol['delta_f2'])} |"
        )
        w("")
        w("**Cromossomo:**")
        w(f"```")
        w(_formatar_cromossomo(sol["X"]))
        w(f"```\n")


    # ── Gráficos ──────────────────────────────────────────────────────────────
    w("## Gráficos\n")
    w('<div align="center">')
    w('  <img src="plot_pareto_front.png" width="400" alt="Frente de Pareto">')
    w('  <img src="plot_convergence_hv.png" width="400" alt="Convergencia HV">')
    w('  <img src="plot_objectives_evol.png" width="400" alt="Evolucao de Objetivos">')
    w('</div>')
    w("")


    # ── Rodapé ────────────────────────────────────────────────────────────────
    w("---")
    w(f"*Gerado em: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")

    # Salvar
    caminho = os.path.join(dir_linha, "report.md")
    with open(caminho, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas_md))
    print(f"  [Report] report.md salvo: {caminho}")
