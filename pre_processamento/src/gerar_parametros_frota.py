"""
gerar_parametros_frota.py
=========================
Consolida os parâmetros físicos (área útil e capacidade de passageiros) dos
padrões de veículo válidos a partir do cadastro bruto de frota.

Saída
-----
data/02_intermed/geral/parametros_frota.json
    Dicionário com as características técnicas por padrão de veículo, pronto
    para ser consumido pela modelagem do NSGA-II.

Uso
---
    # A partir da raiz do projeto pre_processamento/
    python src/gerar_parametros_frota.py

OBS:
    Adicionados filtros hardcoded para remoção de outliers na base de dados
    (ex: veículos com área útil > 30m² ou número de assentos < 5).
"""

import json
import math
import os
import sys

import pandas as pd

# Garante que o diretório raiz do projeto esteja no sys.path, permitindo
# importar PARAMETROS.py independentemente de onde o script é chamado.
_ROOT_DIR = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from PARAMETROS import (
    CAMINHOS,
    DENSIDADE_LEGAL_POR_PADRAO,
    PADRAO_EXCLUIDO,
    PADROES_VALIDOS,
)

# ---------------------------------------------------------------------------
# Constantes locais
# ---------------------------------------------------------------------------

# Caminho para a planilha bruta de cadastro de frota.
# O nome do arquivo é fixado aqui para facilitar troca de versão sem alterar
# a lógica de agregação.
FILE_CADASTRO_FROTA = os.path.join(
    _ROOT_DIR,
    "data", "01_raw", "Frota", "cadastro_frota_abril_2025.xlsx"
)

# Colunas relevantes conforme dicionário de dados (dicionario-de-dados_frota_convencional.md)
COL_PADRAO   = "PADRAO_VEICULO"
COL_AREA     = "AREA_UTIL"        # m² — Área útil do veículo
COL_ASSENTOS = "NUMERO_DE_ASSENTOS"

# Caminho de saída
FILE_SAIDA = os.path.join(
    _ROOT_DIR,
    "data", "02_intermed", "geral", "parametros_frota.json"
)


# ---------------------------------------------------------------------------
# Funções
# ---------------------------------------------------------------------------

def carregar_e_filtrar(caminho: str) -> pd.DataFrame:
    """
    Lê o cadastro de frota e aplica os filtros definidos no ADR:
      - Mantém apenas os padrões listados em PADROES_VALIDOS.
      - Remove explicitamente o padrão PADRAO_EXCLUIDO ("86" — BRT Misto).
      - Descarta linhas com AREA_UTIL nula.

    Parameters
    ----------
    caminho : str
        Caminho absoluto para o arquivo .xlsx de cadastro de frota.

    Returns
    -------
    pd.DataFrame
        DataFrame filtrado e pronto para agregação.
    """
    df = pd.read_excel(caminho)

    # Remoção explícita do padrão excluído antes de qualquer outro filtro,
    # garantindo rastreabilidade da decisão de projeto.
    n_antes = len(df)
    df = df[df[COL_PADRAO] != PADRAO_EXCLUIDO]
    n_excluidos = n_antes - len(df)
    if n_excluidos > 0:
        print(f"[INFO] {n_excluidos} veículo(s) com padrão '{PADRAO_EXCLUIDO}' (BRT Misto) removido(s).")

    # Filtra somente os padrões ABNT válidos.
    df = df[df[COL_PADRAO].isin(PADROES_VALIDOS)]

    # Descarta linhas sem área útil informada.
    n_antes = len(df)
    df = df.dropna(subset=[COL_AREA])
    n_nulos = n_antes - len(df)
    if n_nulos > 0:
        print(f"[INFO] {n_nulos} veículo(s) com '{COL_AREA}' nulo(s) descartado(s).")

    # Filtros hardcoded para remoção de outliers (anomalias nos dados)
    n_antes = len(df)
    df = df[(df[COL_AREA] <= 30) & (df[COL_ASSENTOS] >= 5)]
    n_outliers = n_antes - len(df)
    if n_outliers > 0:
        print(f"[INFO] {n_outliers} veículo(s) removido(s) como outliers (área > 30 ou assentos < 5).")

    print(f"[INFO] Total de veículos válidos para agregação: {len(df)}")
    return df


def agregar_por_padrao(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula as capacidades (em pé e total) linha a linha para cada veículo,
    evitando distorções de agregação, e em seguida extrai as médias por padrão.
    """
    df_calc = df.copy()
    
    # 1. Aplicar a densidade legal a cada veículo
    df_calc["densidade_legal"] = df_calc[COL_PADRAO].map(DENSIDADE_LEGAL_POR_PADRAO)
    
    # 2. Calcular a capacidade máxima individual de cada veículo
    df_calc["cap_pe_veiculo"] = (df_calc[COL_AREA] * df_calc["densidade_legal"]).apply(math.floor)
    df_calc["capacidade_total_veiculo"] = df_calc[COL_ASSENTOS] + df_calc["cap_pe_veiculo"]

    # 3. Agregar extraindo a capacidade máxima média
    agg = df_calc.groupby(COL_PADRAO).agg(
        media_area_util=(COL_AREA, "mean"),
        moda_assentos=(COL_ASSENTOS, lambda x: int(x.mode().iloc[0])),
        media_assentos=(COL_ASSENTOS, "mean"),
        media_cap_pe=("cap_pe_veiculo", "mean"),
        capacidade_media=("capacidade_total_veiculo", "mean")
    )
    return agg


def calcular_capacidades(agg: pd.DataFrame) -> dict:
    """
    Formata o dicionário de parâmetros de frota.
    A lotação máxima da frota agora reflete a 'Capacidade Máxima Média'
    calculada corretamente linha a linha.
    """
    resultado: dict = {}

    for padrao, linha in agg.iterrows():
        densidade = DENSIDADE_LEGAL_POR_PADRAO[padrao]

        media_area   = linha["media_area_util"]
        moda_assentos = linha["moda_assentos"]
        media_assentos = linha["media_assentos"]
        
        cap_pe_media = linha["media_cap_pe"]
        capacidade_maxima_media = linha["capacidade_media"]

        resultado[padrao] = {
            # --- Agregados brutos ---
            "area_util_media":       round(media_area, 4),
            "moda_assentos":            int(moda_assentos),
            "media_assentos":       round(media_assentos, 2),
            # --- Parâmetro base utilizado ---
            "densidade_legal":  densidade,
            # --- Valores derivados (Média da Frota) ---
            "capacidade_passageiros_pe": round(cap_pe_media, 2),
            
            # Mantemos ambas as chaves para não quebrar compatibilidade
            # com os modelos NSGA-II que já consomem esse JSON.
            "capacidade_media":          round(capacidade_maxima_media, 2),
        }

        print(
            f"  [{padrao}] "
            f"Área média={media_area:.2f} m²  |  "
            f"Densidade={densidade} pass/m²  |  "
            f"Cap.Pé(Média)={cap_pe_media:.2f}  |  "
            f"Assentos(Média)={media_assentos:.2f}  |  "
            f"Capacidade Máxima Média={capacidade_maxima_media:.2f}"
        )

    return resultado


def salvar_json(dados: dict, caminho_saida: str) -> None:
    """
    Persiste o dicionário de parâmetros em JSON formatado.

    Parameters
    ----------
    dados : dict
    caminho_saida : str
    """
    os.makedirs(os.path.dirname(caminho_saida), exist_ok=True)
    with open(caminho_saida, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=4)
    print(f"\n[OK] Parâmetros de frota salvos em: {caminho_saida}")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 65)
    print("  Geração de Parâmetros Físicos da Frota")
    print("=" * 65)
    print(f"  Fonte : {FILE_CADASTRO_FROTA}")
    print(f"  Saída : {FILE_SAIDA}")
    print()

    # 1. Leitura e filtros
    df_filtrado = carregar_e_filtrar(FILE_CADASTRO_FROTA)

    # 2. Agregações por padrão
    print("\n[AGREGAÇÃO]")
    df_agg = agregar_por_padrao(df_filtrado)
    print(df_agg.to_string())

    # 3. Cálculo de capacidades
    print("\n[CAPACIDADES DERIVADAS]")
    parametros_frota = calcular_capacidades(df_agg)

    # 4. Persistência
    salvar_json(parametros_frota, FILE_SAIDA)
