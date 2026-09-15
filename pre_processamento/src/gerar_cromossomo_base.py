"""
gerar_cromossomo_base.py
======================
Infere o "Cromossomo Base Real" de cada linha a partir dos registros
operacionais do MCO (util.csv) cruzados com o cadastro de frota.

Metodologia
-----------
Para cada linha-alvo e para cada dia útil disponível no util.csv:

  1. Atribui um Ciclo_ID sequencial (1, 2, 3 ...) às viagens do dia,
     seguindo a mesma lógica de calcular_headways.py:
       - Bidirecional (PC=1 e PC=2): apenas viagens PC=1 ordenadas por SAIDA
         definem a sequência de ciclos. O tipo de veículo é o do ônibus PC=1.
       - Circular (só PC=1): cada viagem PC=1 ordenada por SAIDA é um ciclo.

  2. Cruza o número do VEICULO com o cadastro de frota para obter o
     PADRAO_VEICULO (ex: "CONVENCIONAL") e converte para o índice inteiro
     usado pelo NSGA-II:
         0 = MINIÔNIBUS
         1 = CONVENCIONAL
         2 = BRT PADRON
         3 = BRT ARTICULADO

  3. Monta uma matriz pivô  [Ciclo_ID × Data]  com os tipos inteiros e
     extrai a MODA por Ciclo_ID (tipo mais frequente naquela posição entre
     os dias úteis observados).

  4. Salva o resultado final em:
         data/03_processed/cromossomo_base.json

     Schema JSON:
         {
           "<linha_id>": {
             "n_ciclos": <int>,
             "cromossomo": [<int>, ...],     # len = n_ciclos, valores 0-3
             "cobertura_pct": <float>,       # % ciclos com dado empírico
             "dias_uteis_usados": <int>
           },
           ...
         }

Uso
---
    # A partir da raiz do projeto pre_processamento/
    python src/gerar_cromossomo_base.py

Dependências
------------
    pip install pandas openpyxl scipy
"""

import json
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats as scipy_stats

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from PARAMETROS import CAMINHOS, LINHAS_ALVO, PADROES_VALIDOS

# ---------------------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------------------

_ROOT_DIR = os.path.join(os.path.dirname(__file__), "..")

# Entrada: util.csv por linha (gerado por filtrar_mco.py)
DIR_MCO_LINHAS = os.path.join(_ROOT_DIR, "data", "02_intermed", "mco_linhas")

# Entrada: cadastro de frota
FILE_CADASTRO_FROTA = os.path.join(
    _ROOT_DIR, "data", "01_raw", "Frota", "cadastro_frota_abril_2025.xlsx"
)

# Saída
FILE_SAIDA = os.path.join(_ROOT_DIR, "data", "03_processed", "cromossomo_base.json")

# Mapeamento PADRAO_VEICULO (ABNT) → índice inteiro do NSGA-II
# Deve estar alinhado com PADROES_VALIDOS em PARAMETROS.py
PADRAO_PARA_IDX: dict[str, int] = {
    "MINIÔNIBUS":    0,
    "CONVENCIONAL":  1,
    "BRT PADRON":    2,
    "BRT ARTICULADO": 3,
}

# Inteiro de fallback quando o veículo não está no cadastro de frota
# (usa Convencional, tipo predominante, conforme decisão do projeto)
FALLBACK_TIPO: int = 0

# ---------------------------------------------------------------------------
# Funções auxiliares
# ---------------------------------------------------------------------------


def _carregar_mapa_veiculo_tipo(caminho_frota: str) -> dict[str, int]:
    """
    Lê o Excel de frota e retorna um dicionário:
        NUMERO_VEICULO (str) → índice inteiro (0-3)

    Veículos com PADRAO_VEICULO fora de PADROES_VALIDOS são descartados
    (ex: padrão "86" — BRT Misto).
    """
    df = pd.read_excel(caminho_frota, dtype=str)
    df["NUMERO_VEICULO"] = df["NUMERO_VEICULO"].str.strip()
    df["PADRAO_VEICULO"] = df["PADRAO_VEICULO"].str.strip()

    # Mantém apenas padrões válidos mapeáveis
    df = df[df["PADRAO_VEICULO"].isin(PADRAO_PARA_IDX)]

    mapa = {
        row["NUMERO_VEICULO"]: PADRAO_PARA_IDX[row["PADRAO_VEICULO"]]
        for _, row in df.iterrows()
    }
    print(f"[FROTA] {len(mapa)} veículos mapeados (padrões válidos).")
    return mapa


def _ciclos_de_um_dia_bidirecional(df_dia: pd.DataFrame) -> pd.DataFrame:
    """
    Para linha bidirecional: extrai PC=1 e PC=2, trunca pelo mínimo de viagens
    entre os dois sentidos para parear ciclos perfeitamente (igual a calcular_headways.py).

    Retorna DataFrame com colunas [Ciclo_ID, VEICULO].
    """
    df_pc1 = df_dia[df_dia["PC"] == "1"].sort_values("SAIDA").reset_index(drop=True)
    df_pc2 = df_dia[df_dia["PC"] == "2"].sort_values("SAIDA").reset_index(drop=True)
    
    n = min(len(df_pc1), len(df_pc2))
    if n == 0:
        return pd.DataFrame(columns=["Ciclo_ID", "VEICULO"])
        
    df_pc1 = df_pc1.iloc[:n].copy()
    df_pc1["Ciclo_ID"] = df_pc1.index + 1
    return df_pc1[["Ciclo_ID", "VEICULO"]]


def _ciclos_de_um_dia_circular(df_dia: pd.DataFrame) -> pd.DataFrame:
    """
    Para linha circular: cada viagem PC=1 ordenada por SAIDA é um ciclo.

    Retorna DataFrame com colunas [Ciclo_ID, VEICULO].
    """
    df_pc1 = df_dia[df_dia["PC"] == "1"].sort_values("SAIDA").reset_index(drop=True)
    df_pc1["Ciclo_ID"] = df_pc1.index + 1
    return df_pc1[["Ciclo_ID", "VEICULO"]]


def _processar_linha(
    linha_id: str,
    mapa_veiculo: dict[str, int],
) -> dict:
    """
    Processa uma linha e retorna o dicionário com o cromossomo base real.
    """
    caminho_util = os.path.join(DIR_MCO_LINHAS, linha_id, "util.csv")
    if not os.path.exists(caminho_util):
        print(f"  [AVISO] Arquivo não encontrado: {caminho_util}")
        return {}

    df = pd.read_csv(caminho_util, sep=";", dtype=str)
    df["SAIDA"] = pd.to_datetime(df["SAIDA"], errors="coerce")
    df["VEICULO"] = df["VEICULO"].str.strip()
    df["PC"] = df["PC"].str.strip()
    df["VIAGEM"] = df["VIAGEM"].str.strip()  # Data da operação (ex: '01/09/2025')

    # Remove registros sem horário de saída válido
    df = df.dropna(subset=["SAIDA"])

    # Detecta tipo de linha (bidirecional ou circular)
    pcs_presentes = set(df["PC"].unique())
    eh_bidirecional = "2" in pcs_presentes

    if eh_bidirecional:
        print(f"  Tipo: Bidirecional")
        fn_ciclos = _ciclos_de_um_dia_bidirecional
        df_trabalho = df.copy()
    else:
        print(f"  Tipo: Circular")
        fn_ciclos = _ciclos_de_um_dia_circular
        df_trabalho = df.copy()

    # Processa cada dia útil
    dias = df_trabalho["VIAGEM"].unique()
    registros: list[dict] = []

    n_veiculos_nao_mapeados = 0

    for data in dias:
        df_dia = df_trabalho[df_trabalho["VIAGEM"] == data]
        df_ciclos = fn_ciclos(df_dia)

        for _, row in df_ciclos.iterrows():
            ciclo_id = int(row["Ciclo_ID"])
            veiculo_str = str(row["VEICULO"])

            tipo_int = mapa_veiculo.get(veiculo_str)
            if tipo_int is None:
                tipo_int = FALLBACK_TIPO
                n_veiculos_nao_mapeados += 1

            registros.append({
                "Ciclo_ID": ciclo_id,
                "Data":     data,
                "tipo_int": tipo_int,
            })

    if not registros:
        print(f"  [AVISO] Nenhum ciclo processado para {linha_id}.")
        return {}

    if n_veiculos_nao_mapeados > 0:
        pct = 100 * n_veiculos_nao_mapeados / len(registros)
        print(f"  [AVISO] {n_veiculos_nao_mapeados} registros ({pct:.1f}%) usaram "
              f"fallback (veículo não encontrado no cadastro).")

    df_reg = pd.DataFrame(registros)
    n_dias = df_reg["Data"].nunique()

    # Monta pivot: linhas=Ciclo_ID, colunas=Data, valores=tipo_int
    pivot = df_reg.pivot_table(
        index="Ciclo_ID",
        columns="Data",
        values="tipo_int",
        aggfunc="first",  # Em caso de duplicata no mesmo dia, usa o primeiro
    )

    # Moda por Ciclo_ID (linha com mais frequência entre os dias)
    # scipy.stats.mode retorna o menor valor em caso de empate (comportamento determinístico)
    n_ciclos = int(pivot.index.max())
    cromossomo = []
    cobertura_count = 0

    for ciclo_id in range(1, n_ciclos + 1):
        if ciclo_id in pivot.index:
            valores_dia = pivot.loc[ciclo_id].dropna().astype(int).values
            if len(valores_dia) > 0:
                moda_result = scipy_stats.mode(valores_dia, keepdims=True)
                cromossomo.append(int(moda_result.mode[0]))
                cobertura_count += 1
            else:
                # Ciclo sem nenhum dado: usa fallback
                cromossomo.append(FALLBACK_TIPO)
        else:
            # Ciclo_ID ausente do pivot: usa fallback
            cromossomo.append(FALLBACK_TIPO)

    cobertura_pct = round(100.0 * cobertura_count / n_ciclos, 2) if n_ciclos > 0 else 0.0

    print(f"  [{linha_id}] {n_ciclos} ciclos | {n_dias} dias úteis | "
          f"cobertura empírica={cobertura_pct}%")
    print(f"  Cromossomo: {cromossomo}")

    return {
        "n_ciclos":          n_ciclos,
        "cromossomo":        cromossomo,
        "cobertura_pct":     cobertura_pct,
        "dias_uteis_usados": n_dias,
    }


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def gerar_cromossomo_base() -> None:
    print("=" * 65)
    print("  Geração do Cromossomo Base Real (Baseline Empírico)")
    print("=" * 65)
    print(f"  Frota : {FILE_CADASTRO_FROTA}")
    print(f"  MCO   : {DIR_MCO_LINHAS}")
    print(f"  Saída : {FILE_SAIDA}")
    print()

    # 1. Mapa veículo → tipo inteiro
    mapa_veiculo = _carregar_mapa_veiculo_tipo(FILE_CADASTRO_FROTA)

    # 2. Processa cada linha-alvo
    resultado: dict = {}
    for linha_id in LINHAS_ALVO:
        print(f"\n[{linha_id}]")
        dados = _processar_linha(linha_id, mapa_veiculo)
        if dados:
            resultado[linha_id] = dados

    # 3. Persiste JSON
    os.makedirs(os.path.dirname(FILE_SAIDA), exist_ok=True)
    with open(FILE_SAIDA, "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=4)

    print(f"\n[OK] cromossomo_base.json salvo em: {FILE_SAIDA}")
    print("\nResumo:")
    for linha_id, dados in resultado.items():
        print(f"  {linha_id}: {dados['n_ciclos']} ciclos, "
              f"cobertura={dados['cobertura_pct']}%, "
              f"dias={dados['dias_uteis_usados']}")


if __name__ == "__main__":
    gerar_cromossomo_base()
