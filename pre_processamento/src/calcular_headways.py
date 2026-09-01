"""Calcula o headway médio por posição de ciclo (Ciclo_ID) ao longo dos dias úteis.

Dependências:
  Nenhuma (lê diretamente o MCO bruto)

Entradas:
  CAMINHOS.FILE_MCO (MCO bruto, definido em PARAMETROS.py)

Saídas:
  data/02_intermed/linha_linha/headways/<linha>.csv

Schema da Saída:
  [Linha, Tipo_Dia, Ciclo_ID, Saida_PC1_Min, Saida_PC2_Min, Headway_Seg]
  - Saida_PC2_Min = NaN para linhas circulares (apenas PC=1)

Filtros/Premissas:
  - Apenas dias úteis (TIPO DIA = '8') — ADR 0015
  - PC=0 (posicionamento) e PC=3 (transferência) são ignorados
  - Viagens com ocorrências, vazias (catraca=0) são ignoradas
  - Headway calculado por dia calendário (coluna VIAGEM = data da operação),
    depois agregado como MÉDIA por Ciclo_ID entre os dias
  - Último ciclo do dia: headway repetido do ciclo anterior (fallback por dia)

Metodologia:
  A coluna VIAGEM do MCO contém a data da operação. Sem agrupar por data,
  viagens de dias diferentes com horários similares seriam emparelhadas
  erroneamente, gerando headways de segundos.

  Dois tipos de linha são tratados:
    - Bidirecional (PC∈{1,2}): pareia PC1 (ida) com PC2 (volta) por ordem
      cronológica dentro do dia. Headway = diff de Saida_PC1 entre ciclos.
    - Circular (só PC=1): uma viagem = um ciclo completo.
      Headway = diff de Saida_PC1 entre viagens consecutivas.

  Após calcular headways por dia, agrega por Ciclo_ID via média aritmética
  entre os dias úteis do período, produzindo um headway representativo
  para cada posição de viagem no quadro horário.
"""

import os
import numpy as np
import pandas as pd
from PARAMETROS import CAMINHOS, LINHAS_ALVO

FILE_MCO = CAMINHOS.FILE_MCO
OUTPUT_DIR = CAMINHOS.DIR_HEADWAYS

TIPO_DIA_UTIL = '8'
# PC=0: posicionamento (sem passageiros); PC=3: transferência — ambos ignorados
PC_VALIDOS_BIDIRECIONAL = {'1', '2'}
PC_CIRCULAR = {'1'}


def parse_tempo(t_str: str) -> float | None:
    """Converte 'HH:MM' em minutos totais. Retorna None se inválido."""
    try:
        h, m = map(int, str(t_str).split(':'))
        return h * 60 + m
    except Exception:
        return None


def _headways_de_serie(saidas: list[float]) -> list[float]:
    """Calcula headways de uma série ordenada de saídas (em minutos).

    Headway[i] = saidas[i+1] - saidas[i]
    Headway[último] = Headway[penúltimo]  (fallback: repete anterior)
    """
    n = len(saidas)
    if n == 0:
        return []
    if n == 1:
        return [0.0]  # Sentinela: único ciclo no dia, headway indefinido

    hw = [saidas[i + 1] - saidas[i] for i in range(n - 1)]
    hw.append(hw[-1])  # Repete o último
    return hw


def _processar_dia_bidirecional(df_dia: pd.DataFrame) -> pd.DataFrame | None:
    """Para um único dia de operação de linha bidirecional.

    Retorna DataFrame com colunas [Ciclo_ID, Saida_PC1_Min, Saida_PC2_Min, Headway_Min]
    ou None se não houver pares válidos.
    """
    pc1 = (
        df_dia[df_dia['PC'] == '1']
        .sort_values('Saida_Min')['Saida_Min']
        .values
    )
    pc2 = (
        df_dia[df_dia['PC'] == '2']
        .sort_values('Saida_Min')['Saida_Min']
        .values
    )

    n = min(len(pc1), len(pc2))
    if n == 0:
        return None

    pc1, pc2 = pc1[:n], pc2[:n]
    headways = [hw * 60 for hw in _headways_de_serie(pc1.tolist())]

    return pd.DataFrame({
        'Ciclo_ID': range(1, n + 1),
        'Saida_PC1_Min': pc1,
        'Saida_PC2_Min': pc2,
        'Headway_Seg': headways,
    })


def _processar_dia_circular(df_dia: pd.DataFrame) -> pd.DataFrame | None:
    """Para um único dia de operação de linha circular (só PC=1).

    Retorna DataFrame com colunas [Ciclo_ID, Saida_PC1_Min, Saida_PC2_Min, Headway_Min]
    ou None se não houver viagens válidas.
    """
    pc1 = (
        df_dia[df_dia['PC'] == '1']
        .sort_values('Saida_Min')['Saida_Min']
        .values
    )

    n = len(pc1)
    if n == 0:
        return None

    headways = [hw * 60 for hw in _headways_de_serie(pc1.tolist())]

    return pd.DataFrame({
        'Ciclo_ID': range(1, n + 1),
        'Saida_PC1_Min': pc1,
        'Saida_PC2_Min': np.nan,   # Circular: sem sentido de volta separado
        'Headway_Seg': headways,
    })


def calcular_headways():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("Carregando MCO...")
    df_mco = pd.read_csv(FILE_MCO, sep=';', dtype=str)
    df_mco.columns = df_mco.columns.str.strip()
    df_mco['LINHA'] = df_mco['LINHA'].str.strip()
    df_mco['SUBLINHA'] = df_mco['SUBLINHA'].str.strip()
    df_mco['VIAGEM'] = df_mco['VIAGEM'].str.strip()   # Data da operação
    df_mco['TOTAL USUARIOS'] = pd.to_numeric(df_mco['TOTAL USUARIOS'], errors='coerce').fillna(0)

    for linha_id in LINHAS_ALVO:
        linha_base, sublinha_num = linha_id.split('_')
        sublinha_num = str(int(sublinha_num))

        print(f"\nCalculando Headways para {linha_id}...")

        # 1. Filtro base: linha + dia útil
        df_linha = df_mco[
            (df_mco['LINHA'] == linha_base) &
            (df_mco['SUBLINHA'] == sublinha_num) &
            (df_mco['TIPO DIA'] == TIPO_DIA_UTIL)
        ].copy()

        if df_linha.empty:
            print(f"  [AVISO] Sem registros de dias úteis no MCO para {linha_id}.")
            continue

        # 2. Filtros de qualidade
        mask_valida = (
            (df_linha['OCORRENCIA'].isna() | (df_linha['OCORRENCIA'].str.strip() == '')) &
            (df_linha['TOTAL USUARIOS'] > 0) &
            (df_linha['PC'].isin({'1', '2'}))   # PC=0 e PC=3 já excluídos aqui
        )
        df_linha = df_linha[mask_valida].copy()

        if df_linha.empty:
            print(f"  [AVISO] Sem viagens válidas após filtros para {linha_id}.")
            continue

        # 3. Converter saída para minutos
        df_linha['Saida_Min'] = df_linha['SAIDA'].apply(parse_tempo)
        df_linha = df_linha.dropna(subset=['Saida_Min'])

        # 4. Detectar tipo de linha: bidirecional ou circular
        pcs_presentes = set(df_linha['PC'].unique())
        eh_bidirecional = '2' in pcs_presentes

        if eh_bidirecional:
            print(f"  Tipo: Bidirecional (PC ∈ {sorted(pcs_presentes)})")
            fn_dia = _processar_dia_bidirecional
        else:
            print(f"  Tipo: Circular (PC ∈ {sorted(pcs_presentes)})")
            fn_dia = _processar_dia_circular

        # 5. Calcular headways por dia calendário
        dias = df_linha['VIAGEM'].unique()
        resultados_por_dia = []

        for data in dias:
            df_dia = df_linha[df_linha['VIAGEM'] == data]
            df_ciclos = fn_dia(df_dia)
            if df_ciclos is not None:
                df_ciclos['Data'] = data
                resultados_por_dia.append(df_ciclos)

        if not resultados_por_dia:
            print(f"  [AVISO] Nenhum ciclo válido encontrado para {linha_id}.")
            continue

        df_todos_dias = pd.concat(resultados_por_dia, ignore_index=True)
        n_dias = df_todos_dias['Data'].nunique()

        # 6. Agregar: média por Ciclo_ID entre os dias
        agg = {
            'Saida_PC1_Min': 'mean',
            'Headway_Seg': 'mean',
        }
        if eh_bidirecional:
            agg['Saida_PC2_Min'] = 'mean'

        df_resultado = (
            df_todos_dias
            .groupby('Ciclo_ID', as_index=False)
            .agg(agg)
        )

        df_resultado.insert(0, 'Linha', linha_id)
        df_resultado.insert(1, 'Tipo_Dia', 'util')

        # Garante coluna mesmo para circulares (NaN)
        if 'Saida_PC2_Min' not in df_resultado.columns:
            df_resultado['Saida_PC2_Min'] = np.nan

        # Reordenar colunas
        df_resultado = df_resultado[[
            'Linha', 'Tipo_Dia', 'Ciclo_ID',
            'Saida_PC1_Min', 'Saida_PC2_Min', 'Headway_Seg'
        ]]
        df_resultado = df_resultado.round(2)

        # 7. Salvar
        out_file = os.path.join(OUTPUT_DIR, f"{linha_id}.csv")
        df_resultado.to_csv(out_file, sep=';', index=False)

        print(f"  [{linha_id}] {len(df_resultado)} ciclos × {n_dias} dias úteis → {out_file}")
        print(f"  Headway médio: {df_resultado['Headway_Seg'].mean():.1f} seg | "
              f"min: {df_resultado['Headway_Seg'].min():.1f} | "
              f"max: {df_resultado['Headway_Seg'].max():.1f}")


if __name__ == '__main__':
    calcular_headways()
