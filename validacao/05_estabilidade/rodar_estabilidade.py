import sys
import os
import pickle
import numpy as np

from pymoo.optimize import minimize
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.operators.sampling.rnd import IntegerRandomSampling
from pymoo.operators.crossover.pntx import TwoPointCrossover
from pymoo.termination.default import DefaultMultiObjectiveTermination

otimizacao_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'otimizacao'))
raiz_repo = os.path.dirname(otimizacao_dir)

if raiz_repo not in sys.path:
    sys.path.insert(0, raiz_repo)
if otimizacao_dir not in sys.path:
    sys.path.insert(0, otimizacao_dir)

from src.mutacao import MutacaoAleatoriaInteira
from src.problema import MVT_VSP
from src.PARAMETROS import caminho_pkl, POP_SIZE, N_GEN, FTOL, PERIOD

def run_stability():
    LINHA_ALVO = '638_01'
    N_RUNS = 10

    print(f"==========================================")
    print(f" Iniciando Análise de Estabilidade (N-Runs)")
    print(f" Linha: {LINHA_ALVO}")
    print(f" Runs: {N_RUNS}")
    print(f" Pop: {POP_SIZE}, Gen: {N_GEN}")
    print(f"==========================================")

    with open(caminho_pkl, "rb") as f:
        dados = pickle.load(f)
    
    problema = MVT_VSP(
        dados['dias']['util'][LINHA_ALVO],
        dados['parametros_frota']
    )
    n_ciclos = problema.n_ciclos

    resultados = {}

    for i in range(1, N_RUNS + 1):
        print(f"\n---> Executando Run {i}/{N_RUNS} (Seed={i})...")
        
        algoritmo = NSGA2(
            pop_size=POP_SIZE,
            sampling=IntegerRandomSampling(),
            crossover=TwoPointCrossover(),
            mutation=MutacaoAleatoriaInteira(probabilidade=1.0 / n_ciclos),
            eliminate_duplicates=True
        )

        termination = DefaultMultiObjectiveTermination(
            xtol=1e-8,
            cvtol=1e-6,
            ftol=FTOL,
            period=PERIOD,
            n_max_gen=N_GEN
        )

        resultado = minimize(
            problem=problema,
            algorithm=algoritmo,
            termination=termination,
            verbose=False,
            save_history=False,
            seed=i
        )

        resultados[f'F_run_{i}'] = resultado.F
        resultados[f'X_run_{i}'] = resultado.X
        print(f"     Encontradas {len(resultado.F)} soluções na fronteira. Tempo: {resultado.exec_time:.1f}s")

    out_file = os.path.join(os.path.dirname(__file__), 'resultados_estabilidade.npz')
    np.savez(out_file, **resultados)
    print(f"\n[OK] Resultados salvos em: {out_file}")

if __name__ == "__main__":
    run_stability()
