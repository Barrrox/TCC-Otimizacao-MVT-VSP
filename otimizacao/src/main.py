"""
main.py
-------
Ponto de entrada do pipeline de otimização MVT-VSP com NSGA-II.

Fluxo de execução para cada linha:
    1. Carrega dados do pkl.
    2. Constrói a estrutura de output (out/YYYYMMDD_HHMMSS/).
    3. Salva metadata.json com hiperparâmetros da run.
    4. Para cada linha:
        a. Configura e executa o NSGA-II.
        b. Avalia o cromossomo baseline.
        c. Salva raw_data.csv com X e F da Frente de Pareto.
        d. Gera os 3 gráficos (Pareto, HV, Evolução).
        e. Gera o relatorio.md comparativo.
    5. Exibe resumo final no terminal.
"""

import sys
import os
import pickle
from datetime import datetime

from pymoo.optimize import minimize
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.operators.sampling.rnd import IntegerRandomSampling
from pymoo.operators.crossover.pntx import TwoPointCrossover
from pymoo.termination.default import DefaultMultiObjectiveTermination

# Configuração de paths
otimizacao_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
raiz_repo = os.path.dirname(otimizacao_dir)

if raiz_repo not in sys.path:
    sys.path.insert(0, raiz_repo)
if otimizacao_dir not in sys.path:
    sys.path.insert(0, otimizacao_dir)

from src.mutacao import MutacaoAleatoriaInteira

from problema import MVT_VSP
from src.PARAMETROS import caminho_pkl, LINHAS, POP_SIZE, N_GEN, FTOL, PERIOD
from src.resultado_manager import criar_estrutura_out, salvar_metadata, salvar_raw_data
from src.baseline import construir_cromossomo_base, avaliar_baseline, info_baseline
from src.visualizacao import plot_pareto_front, plot_convergence_hv, plot_objectives_evol
from src.relatorio import gerar_relatorio



def main():
    inicio_run = datetime.now()
    print(f"\n{'='*60}")
    print(f" NSGA-II MVT-VSP — Run iniciada em {inicio_run.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")

    # ── 1. Carregar dados ────────────────────────────────────────────────────
    print("[1/3] Carregando dados do pkl...")
    with open(caminho_pkl, "rb") as f:
        dados = pickle.load(f)
    print(f"      Linhas disponíveis no pkl: {list(dados['dias']['util'].keys())}\n")

    # ── 2. Criar estrutura de output ─────────────────────────────────────────
    print("[2/3] Criando estrutura de output...")
    caminhos = criar_estrutura_out(LINHAS, otimizacao_dir)
    run_dir   = caminhos["__run_dir__"]
    timestamp = os.path.basename(run_dir)

    salvar_metadata(run_dir, {
        "timestamp_inicio": inicio_run,
        "linhas":           LINHAS,
        "pop_size":         POP_SIZE,
        "n_gen":            N_GEN,
        "caminho_pkl":      caminho_pkl,
    })
    print()

    # ── 3. Otimizar cada linha ───────────────────────────────────────────────
    print("[3/3] Iniciando otimização...\n")

    for linha in LINHAS:
        print(f"  {'-'*50}")
        print(f"  Linha: {linha}")
        print(f"  {'-'*50}")


        dir_linha = caminhos[linha]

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
        print(f"\n  Executando NSGA-II (Pop: {POP_SIZE}, Max Gen: {N_GEN}, Early Stop: {PERIOD} gens)...")
        resultado = minimize(
            problem=problema,
            algorithm=algoritmo,
            termination=termination,
            verbose=True,
            save_history=True,
            seed=1
        )

        X = resultado.X   # Cromossomos da Frente de Pareto
        F = resultado.F   # Objetivos da Frente de Pareto
        print(f"\n  Soluções na Frente de Pareto: {len(F)}")
        print(f"  Tempo de execução: {resultado.exec_time:.1f}s")

        # ── a. Avaliar baseline ──────────────────────────────────────────────
        print("\n  Avaliando baseline...")
        cromossomo_base = construir_cromossomo_base(linha, n_ciclos)
        f_baseline = avaliar_baseline(problema, cromossomo_base)
        info_bl = info_baseline(linha, n_ciclos)
        print(f"  Baseline — f1: R$ {f_baseline[0]:,.2f} | f2: {f_baseline[1]:,.0f} pass·seg")

        # ── b. Salvar dados brutos ───────────────────────────────────────────
        print("\n  Salvando outputs...")
        salvar_raw_data(dir_linha, X, F)

        # ── c. Calcular Knee Point para plots ────────────────────────────────
        from src.relatorio import _calcular_knee_point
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

        print(f"\n  [OK] Linha {linha} concluida. Output em: {dir_linha}\n")


    # ── Resumo final ─────────────────────────────────────────────────────────
    fim_run = datetime.now()
    duracao = (fim_run - inicio_run).total_seconds()
    print(f"{'='*60}")
    print(f" Run concluída em {duracao:.1f}s")
    print(f" Output: {run_dir}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()