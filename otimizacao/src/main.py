"""
main.py
-------
Ponto de entrada do pipeline de otimização MVT-VSP com NSGA-II.

Fluxo de execução para cada linha (`otimizar_linha`):
    a. Configura e executa o NSGA-II (com seed explícita).
    b. Avalia o cromossomo baseline.
    c. Salva raw_data.csv com X e F da Frente de Pareto + history.npz.
    d. Gera os 3 gráficos (Pareto, HV, Evolução).
    e. Gera o relatorio.md comparativo.
    f. Salva resumo.json (métricas escalares da execução, usado na consolidação multi-seed).

Funções públicas:
    - carregar_dados():  carrega o pkl de entrada.
    - otimizar_linha():  executa o pipeline completo para UMA linha e UMA seed.
    - executar_run():    executa todas as linhas para UMA seed numa pasta de run.
    - main():            run oficial única (seed de referência) em out/YYYYMMDD_HHMMSS/.

As execuções independentes (multi-seed) são orquestradas por `rodar_multi_seed.py`.
"""

import sys
import os
import json
import pickle
from datetime import datetime

import numpy as np

from pymoo.optimize import minimize
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.operators.sampling.rnd import IntegerRandomSampling
from pymoo.operators.crossover.pntx import TwoPointCrossover
from pymoo.termination.default import DefaultMultiObjectiveTermination

# Configuração de paths
otimizacao_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
raiz_repo = os.path.dirname(otimizacao_dir)
src_dir = os.path.join(otimizacao_dir, "src")

for _p in (raiz_repo, otimizacao_dir, src_dir):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from src.mutacao import MutacaoAleatoriaInteira

from problema import MVT_VSP
from src.PARAMETROS import caminho_pkl, LINHAS, POP_SIZE, N_GEN, FTOL, PERIOD, SEED_REFERENCIA
from src.resultado_manager import criar_estrutura_out, salvar_metadata, salvar_raw_data, salvar_historico_iteracoes
from src.baseline import construir_cromossomo_base, avaliar_baseline, info_baseline
from src.visualizacao import plot_pareto_front, plot_convergence_hv, plot_objectives_evol
from src.relatorio import gerar_relatorio, _calcular_knee_point


def carregar_dados() -> dict:
    """Carrega o pkl de entrada (estrutura_nsga2.pkl)."""
    with open(caminho_pkl, "rb") as f:
        return pickle.load(f)


def otimizar_linha(
    linha: str,
    dados: dict,
    seed: int,
    dir_linha: str,
    timestamp: str,
    verbose: bool = True,
) -> dict:
    """
    Executa o pipeline completo (NSGA-II + artefatos) para UMA linha com UMA seed.
    
    Args:
        linha (str):      Identificador da linha (ex: '3030_01').
        dados (dict):     Conteúdo do pkl (ver `carregar_dados`).
        seed (int):       Seed do NSGA-II.
        dir_linha (str):  Diretório de saída desta linha/execução (já criado).
        timestamp (str):  Identificador da run (usado no relatório).
        verbose (bool):   Exibe o log por geração do pymoo.

    Returns:
        dict: Resumo escalar da execução (também salvo em resumo.json).
    """
    print(f"  {'-'*50}")
    print(f"  Linha: {linha} | Seed: {seed}")
    print(f"  {'-'*50}")

    # Configura o problema
    problema = MVT_VSP(
        dados['dias']['util'][linha],
        dados['parametros_frota']
    )
    n_ciclos = problema.n_ciclos
    print(f"  Nº de ciclos (variáveis): {n_ciclos}")

    # Configura o algoritmo
    algoritmo = NSGA2(
        pop_size=POP_SIZE,
        sampling=IntegerRandomSampling(),
        crossover=TwoPointCrossover(),
        mutation=MutacaoAleatoriaInteira(probabilidade=1.0 / n_ciclos),
        eliminate_duplicates=True
    )

    # Configura a Política de Parada (Early Stopping)
    termination = DefaultMultiObjectiveTermination(
        xtol=1e-8,
        cvtol=1e-6,
        ftol=FTOL,
        period=PERIOD,
        n_max_gen=N_GEN
    )

    # Executa o NSGA-II
    print(f"\n  Executando NSGA-II (Pop: {POP_SIZE}, Max Gen: {N_GEN}, Early Stop: {PERIOD} gens, Seed: {seed})...")
    resultado = minimize(
        problem=problema,
        algorithm=algoritmo,
        termination=termination,
        verbose=verbose,
        save_history=True,
        seed=seed
    )

    X = resultado.X   # Cromossomos da Frente de Pareto
    F = resultado.F   # Objetivos da Frente de Pareto
    n_gen_exec = len(resultado.history)
    print(f"\n  Soluções na Frente de Pareto: {len(F)}")
    print(f"  Gerações executadas: {n_gen_exec} | Tempo de execução: {resultado.exec_time:.1f}s")

    # ── a. Avaliar baseline ──────────────────────────────────────────────
    print("\n  Avaliando baseline...")
    cromossomo_base = construir_cromossomo_base(linha, n_ciclos)
    f_baseline = avaliar_baseline(problema, cromossomo_base)
    info_bl = info_baseline(linha, n_ciclos)
    print(f"  Baseline — f1: R$ {f_baseline[0]:,.2f} | f2: {f_baseline[1]:,.0f} pass·seg")

    # ── b. Salvar dados brutos ───────────────────────────────────────────
    print("\n  Salvando outputs...")
    salvar_raw_data(dir_linha, X, F)
    salvar_historico_iteracoes(dir_linha, resultado.history)

    # ── c. Calcular Knee Point para plots ────────────────────────────────
    idx_knee = _calcular_knee_point(F)
    f_knee = (float(F[idx_knee, 0]), float(F[idx_knee, 1]))

    # ── d. Gerar gráficos ────────────────────────────────────────────────
    plot_pareto_front(
        dir_linha=dir_linha,
        F=F,
        f_baseline=f_baseline,
        f_knee=f_knee,
        titulo=f"Frente de Pareto — Linha {linha}"
    )

    hv_values = plot_convergence_hv(
        dir_linha=dir_linha,
        history=resultado.history,
        titulo=f"Convergência (HV) — Linha {linha}"
    )

    plot_objectives_evol(
        dir_linha=dir_linha,
        history=resultado.history,
        titulo=f"Evolução dos Objetivos — Linha {linha}"
    )

    # ── e. Gerar relatório ───────────────────────────────────────────────
    gerar_relatorio(
        dir_linha=dir_linha,
        linha=linha,
        timestamp_run=timestamp,
        n_ciclos=n_ciclos,
        F=F,
        X=X,
        f_baseline=f_baseline,
        hv_values=hv_values,
        exec_time=resultado.exec_time,
        info_baseline_str=info_bl,
        pop_size=POP_SIZE,
        n_gen=N_GEN,
    )

    # ── f. Resumo escalar da execução ────────────────────────────────────
    resumo = {
        "linha": linha,
        "seed": seed,
        "pop_size": POP_SIZE,
        "n_gen_max": N_GEN,
        "n_gen_executadas": int(n_gen_exec),
        "parou_por_early_stop": bool(n_gen_exec < N_GEN),
        "exec_time_s": float(resultado.exec_time),
        "n_solucoes": int(len(F)),
        "f1_min": float(np.min(F[:, 0])),
        "f1_max": float(np.max(F[:, 0])),
        "f2_min": float(np.min(F[:, 1])),
        "f2_max": float(np.max(F[:, 1])),
        "hv_final": float(hv_values[-1]),
        "f_baseline": [float(f_baseline[0]), float(f_baseline[1])],
    }
    # resumo.json é gravado por último: serve como marcador de execução concluída.
    with open(os.path.join(dir_linha, "resumo.json"), "w", encoding="utf-8") as f:
        json.dump(resumo, f, indent=2, ensure_ascii=False)

    print(f"\n  [OK] Linha {linha} (seed {seed}) concluida. Output em: {dir_linha}\n")
    return resumo


def executar_run(
    seed: int = SEED_REFERENCIA,
    run_dir: str | None = None,
    linhas: list[str] | None = None,
    verbose: bool = True,
) -> str:
    """
    Executa todas as linhas sequencialmente para UMA seed.

    Args:
        seed (int):            Seed do NSGA-II.
        run_dir (str | None):  Diretório raiz da run. Se None, cria out/YYYYMMDD_HHMMSS/.
        linhas (list | None):  Linhas a processar (default: LINHAS de PARAMETROS).
        verbose (bool):        Exibe o log por geração do pymoo.

    Returns:
        str: Caminho do diretório raiz da run.
    """
    linhas = linhas or LINHAS
    inicio_run = datetime.now()
    print(f"\n{'='*60}")
    print(f" NSGA-II MVT-VSP — Run iniciada em {inicio_run.strftime('%Y-%m-%d %H:%M:%S')} (seed {seed})")
    print(f"{'='*60}\n")

    # ── 1. Carregar dados ────────────────────────────────────────────────────
    print("[1/3] Carregando dados do pkl...")
    dados = carregar_dados()
    print(f"      Linhas disponíveis no pkl: {list(dados['dias']['util'].keys())}\n")

    # ── 2. Criar estrutura de output ─────────────────────────────────────────
    print("[2/3] Criando estrutura de output...")
    caminhos = criar_estrutura_out(linhas, otimizacao_dir, run_dir=run_dir)
    run_dir = caminhos["__run_dir__"]
    timestamp = os.path.basename(run_dir)

    salvar_metadata(run_dir, {
        "timestamp_inicio": inicio_run,
        "linhas":           linhas,
        "seed":             seed,
        "pop_size":         POP_SIZE,
        "n_gen":            N_GEN,
        "ftol":             FTOL,
        "period":           PERIOD,
        "caminho_pkl":      caminho_pkl,
    })
    print()

    # ── 3. Otimizar cada linha ───────────────────────────────────────────────
    print("[3/3] Iniciando otimização...\n")
    for linha in linhas:
        otimizar_linha(linha, dados, seed, caminhos[linha], timestamp, verbose=verbose)

    # ── Resumo final ─────────────────────────────────────────────────────────
    duracao = (datetime.now() - inicio_run).total_seconds()
    print(f"{'='*60}")
    print(f" Run concluída em {duracao:.1f}s")
    print(f" Output: {run_dir}")
    print(f"{'='*60}\n")
    return run_dir


def main():
    """Run oficial única (seed de referência) em out/YYYYMMDD_HHMMSS/."""
    executar_run(seed=SEED_REFERENCIA)


if __name__ == "__main__":
    main()
