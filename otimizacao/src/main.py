import sys
import os
import pickle


from pymoo.optimize import minimize
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.operators.sampling.rnd import IntegerRandomSampling
from pymoo.operators.crossover.pntx import TwoPointCrossover
from pymoo.operators.mutation.rm import ChoiceRandomMutation

otimizacao_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
raiz_repo = os.path.dirname(otimizacao_dir)

if raiz_repo not in sys.path:
    sys.path.insert(0, raiz_repo)
if otimizacao_dir not in sys.path:
    sys.path.insert(0, otimizacao_dir)

from src.modelo import MVT_VSP
from src.PARAMETROS import caminho_pkl, LINHAS


def main():

    # load dados
    with open(caminho_pkl, "rb") as f:
        dados = pickle.load(f)

    # Para cada linha, chama nsga
    for linha in LINHAS:

        problema = MVT_VSP(dados['dias']['util'][linha],
                      dados['parametros_frota'])

        algoritmo = NSGA2(
            pop_size=100,
            sampling=IntegerRandomSampling(),
            crossover=TwoPointCrossover(),
            mutation=ChoiceRandomMutation(prob=1/problema.n_ciclos),
            eliminate_duplicates=True
            )

        # Chama a interface da pymoo para realizar a otimização
        minimize(problem=problema,
                 algorithm=algoritmo)


if __name__ == "__main__":
    main()