import os
import sys
import pickle
import pytest
import copy

otimizacao_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'otimizacao'))
raiz_repo = os.path.abspath(os.path.join(otimizacao_dir, '..'))
sys.path.insert(0, raiz_repo)
sys.path.insert(0, otimizacao_dir)
from src.problema import MVT_VSP
from src.PARAMETROS import caminho_pkl

@pytest.fixture
def setup_zero():
    with open(caminho_pkl, "rb") as f:
        dados = pickle.load(f)
    
    linhaData = copy.deepcopy(dados['dias']['util']['638_01'])
    frotaDados = dados['parametros_frota']
    
    # Forçar demanda zero
    for ciclo in linhaData.ciclos:
        for ponto in ciclo.tabela_mestre:
            ponto.embarques = 0.0
            ponto.taxa_desembarque = 0.0
            
    return linhaData, frotaDados

def test_demanda_zero(setup_zero):
    linhaData, frotaDados = setup_zero
    prob = MVT_VSP(linhaData, frotaDados)
    
    # Todos Convencionais
    x = [1] * prob.n_ciclos
    out = {}
    prob._evaluate(x, out)
    
    f1, f2 = out["F"]
    expected_f1 = sum(linhaData.custo_por_tipo[t] for t in x)
    
    assert f2 == 0.0, f"Desconforto deveria ser 0, retornou {f2}"
    assert abs(f1 - expected_f1) < 1e-5, f"Custo falhou. Esperado: {expected_f1}, Retornado: {f1}"
