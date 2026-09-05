"""
baseline.py
-----------
Constrói e avalia o cromossomo "linha de base" (baseline) que representa
a alocação real de frota observada nas linhas.

Motivação:
    Para comparar as soluções da Frente de Pareto com a situação real,
    precisamos de um ponto de referência no espaço de objetivos (f1, f2).

Estratégia atual (TODO):
    O cromossomo real ainda precisa ser construído com dados empíricos
    (tipo de ônibus realmente utilizado em cada ciclo).
    Por enquanto, usa-se o Convencional (tipo=1) como proxy para TODOS
    os ciclos, pois é o tipo predominante nas linhas estudadas.

TODO:
    - Substituir o proxy por dados reais de alocação de frota por ciclo,
      cruzando os registros de operação com os ciclos do pkl.
"""

import numpy as np
from src.modelo import MVT_VSP


# Mapeamento do tipo de ônibus padrão por linha (proxy inicial)
# Deve ser substituído por dados empíricos quando disponíveis.
TIPO_PADRAO_POR_LINHA: dict[str, int] = {
    "4802A_05": 1,  # Convencional
    "638_01":   1,  # Convencional
    "3030_01":  1,  # Convencional
    "8350_02":  1,  # Convencional
}

# Labels dos tipos de ônibus para exibição
LABEL_TIPO = {0: "Mini", 1: "Convencional", 2: "Padron", 3: "Articulado"}


def construir_cromossomo_base(linha: str, n_ciclos: int) -> np.ndarray:
    """
    Constrói o cromossomo base (linha de base) para uma linha.

    Args:
        linha (str):    Identificador da linha (ex: '638_01').
        n_ciclos (int): Número de ciclos (variáveis de decisão) do problema.

    Returns:
        np.ndarray: Array de inteiros com o tipo de ônibus para cada ciclo.
    """
    tipo = TIPO_PADRAO_POR_LINHA.get(linha, 1)
    return np.full(n_ciclos, tipo, dtype=int)


def avaliar_baseline(problema: MVT_VSP, cromossomo_base: np.ndarray) -> tuple[float, float]:
    """
    Avalia o cromossomo base usando o mesmo modelo matemático do NSGA-II,
    retornando os objetivos (f1_custo, f2_desconforto) para comparação.

    Args:
        problema (MVT_VSP):          Instância do problema da linha.
        cromossomo_base (np.ndarray): Cromossomo da linha de base.

    Returns:
        tuple[float, float]: (f1_custo, f2_desconforto) do baseline.
    """
    out = {}
    problema._evaluate(cromossomo_base, out)
    f1, f2 = float(out["F"][0]), float(out["F"][1])
    return f1, f2


def info_baseline(linha: str, n_ciclos: int) -> str:
    """
    Retorna uma string descritiva do cromossomo base para o relatório.

    Args:
        linha (str):    Identificador da linha.
        n_ciclos (int): Número de ciclos.

    Returns:
        str: Descrição do tipo de ônibus utilizado como baseline.
    """
    tipo = TIPO_PADRAO_POR_LINHA.get(linha, 1)
    return (
        f"**Nota:** Cromossomo base utiliza {LABEL_TIPO[tipo]} (tipo={tipo}) "
        f"para todos os {n_ciclos} ciclos. "
        f"(Proxy — substituir por dados reais de operação.)"
    )
