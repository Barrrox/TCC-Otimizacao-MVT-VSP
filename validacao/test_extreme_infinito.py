import os
import sys
import pickle
import pytest
import math
import copy

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'otimizacao')))
from src.problema import MVT_VSP
from src.PARAMETROS import caminho_pkl

@pytest.fixture
def setup_infinito():
    with open(caminho_pkl, "rb") as f:
        dados = pickle.load(f)
    
    linhaData = copy.deepcopy(dados['dias']['util']['638_01'])
    frotaDados = dados['parametros_frota']
    
    for ciclo in linhaData.ciclos:
        for ponto in ciclo.tabela_mestre:
            ponto.embarques = 1000000.0
            ponto.taxa_desembarque = 0.0 
            
    return linhaData, frotaDados

def test_demanda_infinita(setup_infinito):
    linhaData, frotaDados = setup_infinito
    prob = MVT_VSP(linhaData, frotaDados)
    
    x = [1] * prob.n_ciclos
    out = {}
    
    prob._evaluate(x, out)
    
    f1, f2 = out["F"]
    
    assert not math.isnan(f1) and not math.isinf(f1), f"F1 inválido: {f1}"
    assert not math.isnan(f2) and not math.isinf(f2), f"F2 inválido: {f2}"

    prob_single = MVT_VSP(linhaData, frotaDados)
    prob_single.ciclos = [linhaData.ciclos[0]] 
    prob_single.n_ciclos = 1
    out_1 = {}
    prob_single._evaluate([1], out_1)
    f2_single = out_1["F"][1]

    prob_double = MVT_VSP(linhaData, frotaDados)
    prob_double.ciclos = [linhaData.ciclos[0], linhaData.ciclos[0]] 
    prob_double.n_ciclos = 2
    out_2 = {}
    prob_double._evaluate([1, 1], out_2)
    f2_double = out_2["F"][1]

    if f2_double > (f2_single * 2.1):
        pytest.fail(f"BUG DETECTADO (Sargent - Logical Trace): array_sobra_anterior NÃO RESETA. "
                    f"F2(1 ciclo) = {f2_single:e}, F2(2 ciclos) = {f2_double:e} (Crescimento de {f2_double/f2_single:.2f}x)")
