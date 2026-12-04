import os
import sys
import pickle
import pytest
import math
import copy

otimizacao_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'otimizacao'))
raiz_repo = os.path.abspath(os.path.join(otimizacao_dir, '..'))
sys.path.insert(0, raiz_repo)
sys.path.insert(0, otimizacao_dir)
from src.problema import MVT_VSP
from src.PARAMETROS import caminho_pkl, LINHAS


@pytest.fixture(params=LINHAS)
def setup_infinito(request):
    with open(caminho_pkl, "rb") as f:
        dados = pickle.load(f)

    linhaData = copy.deepcopy(dados['dias']['util'][request.param])
    frotaDados = dados['parametros_frota']

    # Forçar demanda infinita
    for ciclo in linhaData.ciclos:
        for ponto in ciclo.tabela_mestre:
            ponto.embarques = 1000000.0
            ponto.taxa_desembarque = 0.0 # Sem desembarque para maximizar lotação

    return linhaData, frotaDados


def test_demanda_infinita(setup_infinito):
    linhaData, frotaDados = setup_infinito
    prob = MVT_VSP(linhaData, frotaDados)

    # Executa com cromossomo [1, 1, 1...] (Convencional)
    x = [1] * prob.n_ciclos
    out = {}

    # Assert 1: Deve rodar sem Crash/Exceção
    prob._evaluate(x, out)

    f1, f2 = out["F"]

    # O fitness numérico deve se manter válido (sem overflow numpy/float64 gerando inf ou nan)
    assert not math.isnan(f1) and not math.isinf(f1), f"F1 inválido: {f1}"
    assert not math.isnan(f2) and not math.isinf(f2), f"F2 inválido: {f2}"

    # Assert 1b: custo (f1) independe da demanda -> deve ser exatamente a soma dos custos por tipo
    expected_f1 = sum(linhaData.custo_por_tipo[t] for t in x)
    assert abs(f1 - expected_f1) < 1e-5, f"Custo deveria ignorar a demanda. Esperado: {expected_f1}, Retornado: {f1}"

    # Assert 1c: com demanda absurda o desconforto deve ser estritamente positivo
    assert f2 > 0, f"Desconforto deveria ser > 0 com demanda infinita, retornou {f2}"

    # Assert 2: Verificando vazamento de `array_sobra_anterior` (Crescimento descontrolado)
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

    # Se a sobra vaza de um ciclo pro outro (não reinicia a matriz), o Desconforto (f2) de 2 ciclos
    # consecutivos e idênticos na mesma demanda infinita será exponencialmente maior, não apenas 2x.
    # Tolerância para o linear: 2x + 10%
    if f2_double > (f2_single * 2.1):
        pytest.fail(f"BUG DETECTADO (Sargent - Logical Trace): array_sobra_anterior NÃO RESETA. "
                    f"F2(1 ciclo) = {f2_single:e}, F2(2 ciclos) = {f2_double:e} (Crescimento de {f2_double/f2_single:.2f}x)")

    # Para ciclos idênticos e sem vazamento, a relação deve ser praticamente exatamente 2x.
    assert abs(f2_double / f2_single - 2.0) < 1e-6, \
        f"F2 de 2 ciclos idênticos deveria ser 2x o de 1 ciclo. Razão: {f2_double / f2_single:.6f}"
