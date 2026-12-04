import numpy as np

from pymoo.core.problem import ElementwiseProblem
from pymoo.core.sampling import Sampling
from pymoo.core.crossover import Crossover

from src.PARAMETROS import PENALIDADE_SOBRA
from shared.classes import LinhaData


class MVT_VSP(ElementwiseProblem):
    """Classe do Problema MVT_VSP. Herda da classe ElementwiseProblem da pymoo. Essa classe facilita a implementação e paralelização em relação a classe Problem.

    """

    def __init__(self, linhaData : LinhaData, frotaDados: dict):
        """Recebe os dados da linha e parâmetros dos tipos de ônibus para funcionamento

        Args:
            linhaData (LinhaData): dataClass da linha
            frotaDados (dict): dicionário com os dados de cada tipo de ônibus
        """

        self.ciclos = linhaData.ciclos
        self.custo_por_tipo = linhaData.custo_por_tipo
        self.n_ciclos = len(linhaData.ciclos)
        self.frotaDados = frotaDados
        self.n_tipos = 4 # numero de tipos de onibus

        # Inicializa a classe base para um Problema Inteiro
        super().__init__(n_var=self.n_ciclos, # numero de variaveis de decisão. Cada viagem eh uma variável independente.
                            n_obj=2,             # Objetivos (Custo, Desconforto)
                            n_constr=0,
                            xl=0,                # Limite inferior da variavel
                            xu=3,                # Limite superior da variavel
                            vtype=int)           # Tipo da variável (opicional) 

    
    # def _evaluate(self, x : list[int], out, *args, **kwargs):
    def _evaluate(self, x : list[int], out):

        pass_min_total = 0  # inicializa total minutos passageiro
        custo_total = 0     # inicializa custo total 

        n_pontos = len(self.ciclos[0].tabela_mestre)

        

        # Array com numero de sobras para passar de uma viagem v para v+1
        # O index i guarda a sobra do ponto i para o próximo ônibus
        array_sobra_anterior = np.zeros(n_pontos)

        # Para cada viagem (tipo de onibus escolhido)
        for v, tipo_onibus in enumerate(x):

            ##### Calcula CUSTO da solução (f1) #####
            
            custo_total += self.custo_por_tipo[tipo_onibus]
    
            ##### Calcula DESCONFORTO da solução (f2) #####

            ciclo_i = self.ciclos[v]
            tabela_mestre = ciclo_i.tabela_mestre
            assentos = self.frotaDados[tipo_onibus]["assentos"]
            capacidade = self.frotaDados[tipo_onibus]["capacidade"]
            area_util = self.frotaDados[tipo_onibus]["area_util"]

            pass_anterior = 0

            pass_min_viagem = 0
            # Para cada ponto da viagem:
            for i in range(0, n_pontos): # Pula indice 0 

                ponto = tabela_mestre[i]

                ##################################
                ############### TS ###############
                ##################################

                # Desembarques
                # 𝐷𝑣,𝑖 = 𝑃𝑣,𝑖−1 · 𝛼𝑖 
                desembarques = pass_anterior * ponto.taxa_desembarque

                # Lotação nominal
                # 𝐿𝑣,𝑖 = 𝑃𝑣,𝑖−1 + 𝐸𝑣,𝑖 − 𝐷𝑣,𝑖 + 𝑆𝑣−1,𝑖                          
                lot_nominal = pass_anterior + ponto.embarques - desembarques + array_sobra_anterior[i]
                
                # Passageiros que irão seguir viagem (conseguiram entrar no ônibus)
                # 𝑃𝑣,𝑖 = min(𝐿𝑣,𝑖, 𝐶𝑥𝑣)
                pass_abordo = min(lot_nominal, capacidade)

                # Calcular tempo percebido dos passageiros sentados
                # 𝑇𝑆𝑣,𝑖 = 𝑇𝑣,𝑖 · min(𝑃𝑣,𝑖, 𝐴𝑥𝑣)
                TS = ponto.tempo_prox_seg * min(pass_abordo, assentos)

                ##################################
                ############### TE ###############
                ##################################

                # Passageiros em pé
                pass_pe = max(0, pass_abordo - assentos)

                # Fator de aglomeração
                # 𝜌𝑣,𝑖 = max(0, 𝑃𝑣,𝑖 − 𝐴𝑥𝑣 ) / 𝑈𝑥𝑣
                p = pass_pe / area_util

                # Penalidade por aglomeração W
                # 𝑊𝑣,𝑖 = 1.0 + 0.25 · 𝜌𝑣,𝑖 
                W = 1 + p/4
                
                # Calcular tempo percebido dos passageiros em pé
                # 𝑇𝑃𝑣,𝑖 = 𝑇𝑣,𝑖 · 𝑊𝑣,𝑖 · max(0, 𝑃𝑣,𝑖 − 𝐴𝑥𝑣 ) 
                TP = ponto.tempo_prox_seg * W * pass_pe

                ##################################
                ############### TE ###############
                ##################################

                # Sobra de passageiros no ponto i
                # 𝑆𝑣,𝑖 = max(0, 𝐿𝑣,𝑖 − 𝐶𝑥𝑣 )
                sobra_atual = max(0, lot_nominal - capacidade)

                # Calcular tempo percebido dos passageiros deixados para trás
                # 𝑇𝐸𝑣,𝑖 = 𝐻𝑣,𝑖 · 𝑆𝑣,𝑖 
                TE = ciclo_i.headway_seg * sobra_atual

                # Calcular tempo total percebido
                pass_min_viagem += TS + TP + PENALIDADE_SOBRA * TE

                ##################################
                ############### aux ##############
                ##################################    

                # Atualiza numero de passageiros anterior
                pass_anterior = pass_abordo

                # Atualiza array de sobra
                array_sobra_anterior[i] = sobra_atual

            # Atualize pass_min_total
            pass_min_total += pass_min_viagem

        # Guarda resultados finais (f1, f2)
        out["F"] = [custo_total, pass_min_total]