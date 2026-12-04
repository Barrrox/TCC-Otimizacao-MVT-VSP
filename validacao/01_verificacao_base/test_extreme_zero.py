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
from src.PARAMETROS import caminho_pkl, LINHAS


@pytest.fixture(params=LINHAS)
def setup_zero(request):
    with open(caminho_pkl, "rb") as f:
        dados = pickle.load(f)

    linhaData = copy.deepcopy(dados['dias']['util'][request.param])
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


@pytest.mark.parametrize("tipo", [0, 1, 2, 3])
def test_demanda_zero_todos_os_tipos(setup_zero, tipo):
    """Com demanda zero, o custo deve depender só do tipo escolhido e f2 deve ser 0 em qualquer tipo."""
    linhaData, frotaDados = setup_zero
    prob = MVT_VSP(linhaData, frotaDados)

    x = [tipo] * prob.n_ciclos
    out = {}
    prob._evaluate(x, out)

    f1, f2 = out["F"]
    assert f2 == 0.0, f"Desconforto deveria ser 0 para tipo {tipo}, retornou {f2}"
    assert abs(f1 - prob.n_ciclos * linhaData.custo_por_tipo[tipo]) < 1e-5
