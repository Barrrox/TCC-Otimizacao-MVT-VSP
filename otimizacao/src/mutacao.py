import numpy as np
from pymoo.core.mutation import Mutation

class MutacaoAleatoriaInteira(Mutation):
    """
    Operador de mutação puramente aleatória para Problemas Inteiros.
    Para cada gene selecionado para mutação (com probabilidade especificada),
    um novo valor inteiro é escolhido aleatoriamente (distribuição uniforme)
    dentro dos limites do problema [limite_inferior, limite_superior].

    A probabilidade de mutação é por default 1/100
    """

    def __init__(self, probabilidade=1/100, **kwargs):
        super().__init__(**kwargs)
        self.probabilidade = probabilidade

    def _do(self, problema, X, **kwargs):

        Y = X.copy()

        # print(Y[0])

        # Sorteia quais genes sofrerão mutação de forma vetorizada (matriz booleana)
        fazer_mutacao = np.random.random(Y.shape) < self.probabilidade

        # Captura limites do problema
        lim_inf = problema.xl[0]
        lim_sup = problema.xu[0]

        # print(fazer_mutacao[0])

        # Aplica a mutação usando operação vetorial do pymoo
        num_mutacoes = np.sum(fazer_mutacao) # sum conta True como 1 e False como 0
        if num_mutacoes > 0:
            # Quantas opções possíveis de ônibus existem? (Ex: 3 - 0 + 1 = 4)
            n_opcoes = (lim_sup - lim_inf) + 1

            # Sorteia um "salto" aleatório (de 1 até n_opcoes-1) para cada gene mutado
            saltos = np.random.randint(1, n_opcoes, size=num_mutacoes)

            # Valores originais que estão sofrendo mutação
            valores_antigos = Y[fazer_mutacao]

            # Aplica o salto de forma circular (módulo) para garantir um valor DIFERENTE
            novos_valores = lim_inf + ((valores_antigos - lim_inf) + saltos) % n_opcoes

            # Injeta os novos valores
            Y[fazer_mutacao] = novos_valores

        # print(Y[0])
        # input()
        return Y
