"""
executar_sensibilidade.py
-------------------------
Executa o NSGA-II nas 4 linhas variando PENALIDADE_SOBRA (1x, 2x e 3x)
e persiste o histórico de cada execução em history.npz.

Saídas: validacao/04_analise_sensibilidade/out/<linha>/fator_<k>x/{history.npz, raw_data.csv}
"""

import os
import sys
import pickle

AQUI = os.path.dirname(os.path.abspath(__file__))
OTIMIZACAO_DIR = os.path.abspath(os.path.join(AQUI, "..", "..", "otimizacao"))
RAIZ_REPO = os.path.abspath(os.path.join(OTIMIZACAO_DIR, ".."))
sys.path.insert(0, RAIZ_REPO)
sys.path.insert(0, OTIMIZACAO_DIR)

from pymoo.optimize import minimize
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.operators.sampling.rnd import IntegerRandomSampling
from pymoo.operators.crossover.pntx import TwoPointCrossover
from pymoo.termination.default import DefaultMultiObjectiveTermination

import src.problema as modulo_problema
from src.problema import MVT_VSP
from src.mutacao import MutacaoAleatoriaInteira
from src.PARAMETROS import caminho_pkl, PENALIDADE_SOBRA, POP_SIZE, N_GEN, FTOL, PERIOD
from src.resultado_manager import salvar_raw_data, salvar_historico_iteracoes

LINHAS = ['3030_01']
FATORES = [1, 2, 3]
PENALIDADE_BASE = PENALIDADE_SOBRA
OUT_DIR = os.path.join(AQUI, "out")


def executar(linha, fator, dados):
    dir_fator = os.path.join(OUT_DIR, linha, f"fator_{fator}x")
    if os.path.exists(os.path.join(dir_fator, "history.npz")):
        return
    os.makedirs(dir_fator, exist_ok=True)

    modulo_problema.PENALIDADE_SOBRA = PENALIDADE_BASE * fator
    
    problema = MVT_VSP(dados["dias"]["util"][linha], dados["parametros_frota"])
    algoritmo = NSGA2(
        pop_size=POP_SIZE,
        sampling=IntegerRandomSampling(),
        crossover=TwoPointCrossover(),
        mutation=MutacaoAleatoriaInteira(probabilidade=1.0 / problema.n_ciclos),
        eliminate_duplicates=True,
    )
    termination = DefaultMultiObjectiveTermination(
        xtol=1e-8, cvtol=1e-6, ftol=FTOL, period=PERIOD, n_max_gen=N_GEN
    )
    resultado = minimize(problema, algoritmo, termination,
                         verbose=False, save_history=True, seed=1)

    salvar_raw_data(dir_fator, resultado.X, resultado.F)
    salvar_historico_iteracoes(dir_fator, resultado.history)
    print(f"[{linha} | fator {fator}x] concluído: {resultado.exec_time:.1f}s, {len(resultado.history)} gerações.")


def main():
    with open(caminho_pkl, "rb") as f:
        dados = pickle.load(f)
    print(f"Sensibilidade iniciada | pop={POP_SIZE} | n_gen={N_GEN} | pen_base={PENALIDADE_BASE}")
    for linha in LINHAS:
        for fator in FATORES:
            executar(linha, fator, dados)


if __name__ == "__main__":
    main()
