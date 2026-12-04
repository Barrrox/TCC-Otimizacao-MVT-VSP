"""
baseline.py
-----------
Constrói e avalia o cromossomo "linha de base" (baseline) que representa
a alocação real de frota observada nas linhas.

Motivação:
    Para comparar as soluções da Frente de Pareto com a situação real,
    precisamos de um ponto de referência no espaço de objetivos (f1, f2).

Estratégia (dados empíricos):
    O cromossomo base é inferido a partir dos registros operacionais do MCO:
    para cada posição de ciclo (Ciclo_ID), foi calculada a MODA do tipo de
    ônibus utilizado ao longo de todos os dias úteis do período amostrado.

    O dado está pré-processado em:
        pre_processamento/data/03_processed/cromossomo_base.json

    Schema do JSON:
        {
          "<linha_id>": {
            "n_ciclos":          <int>,
            "cromossomo":        [<int>, ...],   # 0=Mini, 1=Conv, 2=Padron, 3=Art
            "cobertura_pct":     <float>,        # % ciclos com dado empírico
            "dias_uteis_usados": <int>
          }
        }

    Geração: executar pre_processamento/src/gerar_cromossomo_base.py
"""

import json
import os

import numpy as np

from problema import MVT_VSP

# ---------------------------------------------------------------------------
# Caminho para o JSON gerado pelo pré-processamento
# ---------------------------------------------------------------------------

_DIR_OTIMIZACAO = os.path.dirname(os.path.abspath(__file__))
_FILE_BASELINE = os.path.join(
    _DIR_OTIMIZACAO, "..", "..", "pre_processamento",
    "data", "03_processed", "cromossomo_base.json"
)

# Labels dos tipos de ônibus para exibição
LABEL_TIPO = {0: "Mini", 1: "Convencional", 2: "Padron", 3: "Articulado"}

# Tipo de fallback se a linha não estiver no JSON (não deve ocorrer em produção)
_FALLBACK_TIPO: int = 1


def _carregar_baseline_json() -> dict:
    """Carrega e faz cache do cromossomo_base.json."""
    caminho = os.path.normpath(_FILE_BASELINE)
    if not os.path.exists(caminho):
        raise FileNotFoundError(
            f"[baseline.py] Arquivo de baseline empírico não encontrado:\n"
            f"  {caminho}\n"
            f"  Execute: pre_processamento/src/gerar_cromossomo_base.py"
        )
    with open(caminho, "r", encoding="utf-8") as f:
        return json.load(f)


# Cache em módulo para evitar múltiplas leituras de disco
_BASELINE_CACHE: dict | None = None


def _get_baseline() -> dict:
    global _BASELINE_CACHE
    if _BASELINE_CACHE is None:
        _BASELINE_CACHE = _carregar_baseline_json()
    return _BASELINE_CACHE


# ---------------------------------------------------------------------------
# API pública
# ---------------------------------------------------------------------------


def construir_cromossomo_base(linha: str, n_ciclos: int) -> np.ndarray:
    """
    Constrói o cromossomo base (linha de base) para uma linha a partir
    dos dados empíricos de operação.

    Args:
        linha (str):    Identificador da linha (ex: '638_01').
        n_ciclos (int): Número de ciclos (variáveis de decisão) do problema.

    Returns:
        np.ndarray: Array de inteiros com o tipo de ônibus para cada ciclo.

    Raises:
        FileNotFoundError: Se cromossomo_base.json não existir.
        ValueError: Se n_ciclos não bater com o dado empírico.
    """
    dados = _get_baseline()

    if linha not in dados:
        # Linha ausente no JSON — usa fallback e emite aviso
        print(f"[baseline.py] AVISO: linha '{linha}' não encontrada no "
              f"baseline empírico. Usando Convencional como fallback.")
        return np.full(n_ciclos, _FALLBACK_TIPO, dtype=int)

    entrada = dados[linha]
    cromossomo_json: list[int] = entrada["cromossomo"]
    n_empírico = entrada["n_ciclos"]

    if len(cromossomo_json) != n_ciclos:
        raise ValueError(
            f"[baseline.py] Divergência de n_ciclos para '{linha}': "
            f"PKL={n_ciclos}, cromossomo_base.json={n_empírico}. "
            f"Regere o cromossomo_base.json (gerar_cromossomo_base.py) e o PKL."
        )

    return np.array(cromossomo_json, dtype=int)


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
        str: Descrição do cromossomo base, incluindo metadados empíricos.
    """
    dados = _get_baseline()

    if linha not in dados:
        return (
            f"**Nota:** Cromossomo base usa Convencional (tipo=1) "
            f"para todos os {n_ciclos} ciclos (fallback — linha não no baseline empírico)."
        )

    entrada = dados[linha]
    cromossomo = entrada["cromossomo"]
    cobertura = entrada["cobertura_pct"]
    dias = entrada["dias_uteis_usados"]

    # Distribuição dos tipos no cromossomo
    from collections import Counter
    contagem = Counter(cromossomo)
    dist_str = ", ".join(
        f"{LABEL_TIPO.get(t, str(t))}={v}" for t, v in sorted(contagem.items())
    )

    return (
        f"**Nota:** Cromossomo base inferido empiricamente a partir de "
        f"{dias} dias úteis de operação (cobertura={cobertura}%). "
        f"Distribuição dos tipos: {dist_str}. "
        f"Array: `{cromossomo}`"
    )
