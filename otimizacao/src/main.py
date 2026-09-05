import sys
import os
import pickle


from pymoo.optimize import minimize
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.operators.sampling.rnd import IntegerRandomSampling
from pymoo.operators.crossover.pntx import TwoPointCrossover
from pymoo.operators.mutation.rm import ChoiceRandomMutation
from pymoo.operators.mutation.pm import PolynomialMutation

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
            # mutation=ChoiceRandomMutation(prob=1/problema.n_ciclos),
            mutation=PolynomialMutation(eta=20, vtype=int, prob=1.0/problema.n_ciclos),
            eliminate_duplicates=True
            )

        # algoritmo = algoritmo.setup(problem=problema, verbose=True, progress=True)


        # Chama a interface da pymoo para realizar a otimização
        # Explicação verbose:
        # n_gen  |  n_eval  | n_nds  |      eps      |   indicator
        
        # n_gen     = Numero de gerações até o momento
        # n_val     = Número de vezes que chamou a função de evaluação
        # n_nds     = Número de soluções não dominadas na fronte de Pareto
        # eps       = Maior variação entre os 3 indicadores (nadir, ideal, f) comparando com a geração anterior
        # indicator = indicador que mais sofreu variação (eps).
            # Mais info sobre os indicadores ler docs/Metricas de Convergencia.md
        out = minimize(problem=problema,
                 algorithm=algoritmo,
                 termination=("n_gen", 200),
                 verbose=True)

        print(f"\nTempo de execução: {out.exec_time}")

if __name__ == "__main__":
    main()