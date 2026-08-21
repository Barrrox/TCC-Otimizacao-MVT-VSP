""" Varredura e ranqueamento (fitness) das centenas de linhas da Prefeitura para escolha do TCC.

Dependências:
  Nenhuma (script de análise global isolado).

Entradas:
  CAMINHOS.FILE_MCO (MCO bruto)
  CAMINHOS.INPUT_ITINERARIO (Geometria das rotas)
  CAMINHOS.DIR_ESTIMATIVAS/embarque_por_ped-siu-sublinha_*.csv
  CAMINHOS.DIR_PEDS_LINHA/*.csv (Base Sobe/Desce por linha)

Saídas:
  CAMINHOS.FILE_MEGA_PLANILHA (megadados_linhas.csv)

Schema da Saída:
  [Linha, Tipo, Tem_3_Dias_Tipicos, Qtd_Viagens_MCO, Taxa_Completude_MCO, Taxa_Correspondencia_Pontos, Fator_Pico, Score_Final_Qualidade, Motivo_Poda...]

Filtros/Premissas:
  - Threshold de poda: Linhas devem ter pelo menos 1 dia útil, sábado e domingo na base de Sobe/Desce
  - MCO deve conter no mínimo 10 viagens produtivas para a linha
  - É obrigatório que a linha possua dados em TODAS as bases (Sobe/Desce, MCO, Estimativas, Itinerário)

Metodologia (ADRs relacionados):
  Lê simultaneamente todas as bases brutas do sistema de transporte da Prefeitura e cruza as informações para encontrar as "melhores" linhas para serem usadas no TCC (ADR 0001). Linhas que falham nos critérios mínimos são podadas. As sobreviventes recebem um `Score_Final_Qualidade` baseado em completude do MCO (falhas nas viagens), alinhamento topológico (quantos % dos pontos do Sobe/Desce batem com a Estimativa) e fator de pico de embarque. O resultado foi usado manualmente para decidir as LINHAS_ALVO do PARAMETROS.py.
"""
import pandas as pd
import os
import glob
from PARAMETROS import CAMINHOS

# ==========================================
# 1. Configuração de Caminhos
# ==========================================
DIR_SOBE_DESCE    = CAMINHOS.DIR_PEDS_LINHA
FILE_MCO          = CAMINHOS.FILE_MCO
FILE_ITINERARIO   = CAMINHOS.INPUT_ITINERARIO
FILE_ESTIMATIVAS  = {
    'UTIL'   : f'{CAMINHOS.DIR_ESTIMATIVAS}/embarque_por_ped-siu-sublinha_20240508.csv',
    'SABADO' : f'{CAMINHOS.DIR_ESTIMATIVAS}/embarque_por_ped-siu-sublinha_20240504.csv',
    'DOMINGO': f'{CAMINHOS.DIR_ESTIMATIVAS}/embarque_por_ped-siu-sublinha_20240505.csv',
}

OUTPUT_MEGA_PLANILHA = CAMINHOS.FILE_MEGA_PLANILHA

# ==========================================
# Thresholds de Poda
# ==========================================
MIN_DIAS_UTIL  = 1
MIN_DIAS_SAB   = 1
MIN_DIAS_DOM   = 1
MIN_VIAGENS_MCO = 10

# ==========================================
# Pesos do Score_Final_Qualidade
# Correspondencia + Completude MCO lideram.
# Qtd_Dias_Historico removido: todos os sobreviventes têm exatamente 3 dias.
# ==========================================
PESOS_SCORE = {
    'Taxa_Correspondencia_Pontos': 0.35,
    'Taxa_Completude_MCO'        : 0.30,
    'Fator_Pico'                 : 0.25,
    'Ano_Mais_Recente'           : 0.10,
}

# Dias da semana tal como aparecem nos CSVs brutos (já em lower + strip)
# Útil  = dias de semana (seg a sex)
DIAS_UTIL = {'segunda', 'terca', 'terça', 'quarta', 'quinta', 'sexta', 'util', 'útil'}
DIAS_SAB  = {'sabado', 'sábado'}
DIAS_DOM  = {'domingo'}


# ==========================================
# 2. Helpers
# ==========================================

def _normaliza_sublinha(val) -> str:
    """'01' -> '1', '1' -> '1'.  Garante comparação sem zero à esquerda."""
    try:
        return str(int(str(val).strip()))
    except ValueError:
        return str(val).strip()

def parse_nome_arquivo(arq: str):
    """
    '1502_01.csv' -> ('1502_01', '1502', '1')
    '5503A_02.csv' -> ('5503A_02', '5503A', '2')
    """
    nome = os.path.basename(arq).replace('.csv', '')
    partes = nome.rsplit('_', 1)
    linha_base   = partes[0]
    sublinha_num = _normaliza_sublinha(partes[1])
    return nome, linha_base, sublinha_num


# ==========================================
# 3. Pré-carregamento das Fontes Pesadas
# ==========================================

def carregar_fontes():
    print('\n[CARREGANDO] Fontes pesadas — aguarde...')

    df_mco = pd.read_csv(FILE_MCO, sep=';', encoding='utf-8', dtype=str)
    df_mco.columns = df_mco.columns.str.strip()
    df_mco['LINHA']    = df_mco['LINHA'].str.strip()
    df_mco['SUBLINHA'] = df_mco['SUBLINHA'].apply(_normaliza_sublinha)
    print(f'  MCO        : {len(df_mco):>7,} registros')

    df_itin = pd.read_csv(FILE_ITINERARIO, sep=';', encoding='utf-8', dtype=str)
    df_itin.columns = df_itin.columns.str.strip()
    df_itin['CODIGO_LINHA']    = df_itin['CODIGO_LINHA'].str.strip()
    df_itin['NUMERO_SUBLINHA'] = df_itin['NUMERO_SUBLINHA'].apply(_normaliza_sublinha)
    print(f'  Itinerário : {len(df_itin):>7,} registros')

    dfs_estim = {}
    for tipo, path in FILE_ESTIMATIVAS.items():
        df = pd.read_csv(path, sep=';', encoding='latin1', dtype=str)
        df.columns = df.columns.str.strip()
        df['LINHA']    = df['LINHA'].str.strip()
        df['SUBLINHA'] = df['SUBLINHA'].apply(_normaliza_sublinha)
        dfs_estim[tipo] = df
        print(f'  Estimativas {tipo:7s}: {len(df):>7,} registros')

    print()
    return df_mco, df_itin, dfs_estim


# ==========================================
# 4. Bloco Base — métricas do Sobe/Desce
# ==========================================

def extrair_metricas_base(df: pd.DataFrame, linha_id: str):
    """
    Retorna (stats_dict, desbalanco_dict).
    stats_dict  -> vai para a mega planilha.
    desbalanco_dict -> vai para arquivo separado, não influencia poda/fitness.
    """
    df = df.copy()
    df['Data Pesquisa'] = pd.to_datetime(df['Data Pesquisa'], format='%d/%m/%Y', errors='coerce')
    df['_dia_norm']     = df['Dia Semana'].str.strip().str.lower()

    dias_por_tipo = df.groupby('_dia_norm')['Data Pesquisa'].nunique()

    n_util = sum(dias_por_tipo.get(d, 0) for d in DIAS_UTIL)
    n_sab  = sum(dias_por_tipo.get(d, 0) for d in DIAS_SAB)
    n_dom  = sum(dias_por_tipo.get(d, 0) for d in DIAS_DOM)

    tem_3 = (n_util >= MIN_DIAS_UTIL) and (n_sab >= MIN_DIAS_SAB) and (n_dom >= MIN_DIAS_DOM)
    qtd_dias = int(df['Data Pesquisa'].nunique())
    ano_max  = int(df['Data Pesquisa'].dt.year.max()) if not df['Data Pesquisa'].isna().all() else 0

    tipo_linha = df['Servico'].iloc[0] if 'Servico' in df.columns and not df.empty else 'N/A'

    stats = {
        'Linha'              : linha_id,
        'Tipo'               : tipo_linha,
        'Tem_SobeDesce'      : True,
        'Tem_3_Dias_Tipicos' : tem_3,
        'Dias_Util'          : int(n_util),
        'Dias_Sabado'        : int(n_sab),
        'Dias_Domingo'       : int(n_dom),
        'Qtd_Dias_Historico' : qtd_dias,
        'Ano_Mais_Recente'   : ano_max,
    }

    return stats


# ==========================================
# 5. Checagem MCO
# ==========================================

def checar_mco(linha_base: str, sublinha_num: str, df_mco: pd.DataFrame):
    mask = (df_mco['LINHA'] == linha_base) & (df_mco['SUBLINHA'] == sublinha_num)
    df_linha = df_mco[mask]
    qtd = len(df_linha)
    return {
        'Tem_MCO'           : qtd > 0,
        'Qtd_Viagens_MCO'   : qtd,
        'Tem_MCO_Suficiente': qtd >= MIN_VIAGENS_MCO,
    }, df_linha


# ==========================================
# 6. Checagem Itinerário
# ==========================================

def checar_itinerario(linha_base: str, sublinha_num: str, df_itin: pd.DataFrame):
    mask = (
        (df_itin['CODIGO_LINHA']    == linha_base) &
        (df_itin['NUMERO_SUBLINHA'] == sublinha_num)
    )
    df_linha = df_itin[mask]
    return {
        'Tem_Itinerario'      : len(df_linha) > 0,
        'Qtd_Pontos_Itinerario': int(df_linha['NUMERO_PC'].nunique()) if len(df_linha) > 0 else 0,
    }, df_linha


# ==========================================
# 7. Checagem Estimativas
# ==========================================

def checar_estimativas(linha_base: str, sublinha_num: str, dfs_estim: dict):
    dfs_linha = {}
    flags     = {}
    for tipo, df in dfs_estim.items():
        mask = (df['LINHA'] == linha_base) & (df['SUBLINHA'] == sublinha_num)
        df_linha         = df[mask]
        dfs_linha[tipo]  = df_linha
        flags[f'Tem_Estim_{tipo.capitalize()}'] = len(df_linha) > 0

    return {
        'Tem_Estimativa': any(flags.values()),
        **flags,
    }, dfs_linha


# ==========================================
# 8. Cálculo de Fitness (só para sobreviventes)
# ==========================================

def calcular_fitness(df_base: pd.DataFrame,
                     df_mco_linha: pd.DataFrame,
                     df_itin_linha: pd.DataFrame,
                     dfs_estim_linha: dict) -> dict:

    fitness = {}

    # --- Taxa_Completude_MCO ---
    # % de viagens no MCO que operaram normalmente:
    #   - sem OCORRENCIA 'VI' (viagem incompleta)
    #   - com TOTAL USUARIOS > 0 (efetivamente transportou passageiros)
    # TIPO DIA no MCO é numérico: 8=Útil, 7=Sábado, 1=Domingo
    if len(df_mco_linha) > 0:
        total_viagens = len(df_mco_linha)
        ocorr_valida = df_mco_linha['OCORRENCIA'].astype(str).str.strip().isin(['', 'nan'])
        usuarios_pos = pd.to_numeric(df_mco_linha['TOTAL USUARIOS'], errors='coerce').fillna(0) > 0
        viagens_completas = (ocorr_valida & usuarios_pos).sum()
        taxa_completude = viagens_completas / total_viagens
    else:
        taxa_completude = 0.0
    fitness['Taxa_Completude_MCO'] = round(float(taxa_completude), 4)

    # --- Taxa_Correspondencia_Pontos ---
    # Sequência de PEDs: join por número inteiro (robusto vs. join textual de endereços)
    # ADR 0003: não interpola — apenas mede correspondência existente.
    try:
        seqs_sd = set(pd.to_numeric(df_base['Sequencia do PED'], errors='coerce').dropna().astype(int))
    except Exception:
        seqs_sd = set()

    seqs_estim = set()
    for df_e in dfs_estim_linha.values():
        if len(df_e) > 0 and 'Seq' in df_e.columns:
            seqs_estim |= set(pd.to_numeric(df_e['Seq'], errors='coerce').dropna().astype(int))

    if seqs_sd and seqs_estim:
        taxa_corr = len(seqs_sd & seqs_estim) / len(seqs_sd)
    else:
        taxa_corr = 0.0
    fitness['Taxa_Correspondencia_Pontos'] = round(taxa_corr, 4)

    # --- Fator_Pico ---
    # max_hora / media_hora dos embarques totais nas estimativas (colunas 0-23)
    # Tomamos o maior fator entre os 3 tipos de dia disponíveis.
    colunas_horas = [str(h) for h in range(24)]
    fator_pico = 0.0
    for df_e in dfs_estim_linha.values():
        if len(df_e) == 0:
            continue
        cols = [c for c in colunas_horas if c in df_e.columns]
        if not cols:
            continue
        totais = df_e[cols].apply(pd.to_numeric, errors='coerce').sum()
        media  = totais.mean()
        if media > 0:
            fator_pico = max(fator_pico, totais.max() / media)
    fitness['Fator_Pico'] = round(float(fator_pico), 4)

    return fitness


# ==========================================
# 9. Normalização + Score Final
# ==========================================

def normalizar_e_pontuar(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aplica min-max nas métricas de fitness apenas nos sobreviventes,
    depois calcula Score_Final_Qualidade ponderado.
    """
    mask = df['Motivo_Poda'].isna()
    if mask.sum() == 0:
        return df

    df = df.copy()
    for col in PESOS_SCORE:
        if col not in df.columns:
            df[f'{col}_norm'] = 0.0
            continue
        col_vals = df.loc[mask, col]
        mn, mx   = col_vals.min(), col_vals.max()
        denom    = (mx - mn) if (mx - mn) > 0 else 1.0
        df.loc[mask, f'{col}_norm'] = (col_vals - mn) / denom

    norm_cols = [f'{c}_norm' for c in PESOS_SCORE if f'{c}_norm' in df.columns]
    pesos_vec  = [PESOS_SCORE[c] for c in PESOS_SCORE if f'{c}_norm' in df.columns]

    df.loc[mask, 'Score_Final_Qualidade'] = (
        df.loc[mask, norm_cols].multiply(pesos_vec).sum(axis=1).round(4)
    )
    return df


# ==========================================
# 10. Loop Principal
# ==========================================

def processar_linhas():
    df_mco, df_itin, dfs_estim = carregar_fontes()

    arquivos = sorted(glob.glob(os.path.join(DIR_SOBE_DESCE, '*.csv')))
    total    = len(arquivos)
    print(f'[INÍCIO] {total} sublinhas encontradas.\n')

    resultados  = []

    # Contadores cumulativos de poda
    n_podadas_3dias  = 0
    n_podadas_mco    = 0
    n_podadas_itin   = 0
    n_podadas_estim  = 0
    n_sobreviventes  = 0

    for i, arq in enumerate(arquivos, 1):
        linha_id, linha_base, sublinha_num = parse_nome_arquivo(arq)

        if i == 1 or i % 50 == 0:
            print(f'  [{i:>3}/{total}] {linha_id}')

        df_base = pd.read_csv(arq, sep=';', encoding='utf-8')
        df_base.columns = df_base.columns.str.strip()

        # --- Bloco 1: métricas base ---
        stats = extrair_metricas_base(df_base, linha_id)

        # --- Poda 1: 3 Dias Típicos ---
        if not stats['Tem_3_Dias_Tipicos']:
            stats['Motivo_Poda'] = (
                f"Dias insuf. (U={stats['Dias_Util']}, "
                f"S={stats['Dias_Sabado']}, D={stats['Dias_Domingo']})"
            )
            resultados.append(stats)
            n_podadas_3dias += 1
            continue

        # --- Bloco 2: MCO ---
        mco_stats, df_mco_linha = checar_mco(linha_base, sublinha_num, df_mco)
        stats.update(mco_stats)

        # --- Poda 2: MCO insuficiente ---
        if not stats['Tem_MCO_Suficiente']:
            stats['Motivo_Poda'] = f"MCO insuf. (viagens={stats['Qtd_Viagens_MCO']})"
            resultados.append(stats)
            n_podadas_mco += 1
            continue

        # --- Bloco 3: Itinerário ---
        itin_stats, df_itin_linha = checar_itinerario(linha_base, sublinha_num, df_itin)
        stats.update(itin_stats)

        # --- Poda 3: sem itinerário ---
        if not stats['Tem_Itinerario']:
            stats['Motivo_Poda'] = 'Sem itinerário cadastrado'
            resultados.append(stats)
            n_podadas_itin += 1
            continue

        # --- Bloco 4: Estimativas ---
        estim_stats, dfs_estim_linha = checar_estimativas(linha_base, sublinha_num, dfs_estim)
        stats.update(estim_stats)

        # --- Poda 4: sem estimativas ---
        if not stats['Tem_Estimativa']:
            stats['Motivo_Poda'] = 'Sem estimativas'
            resultados.append(stats)
            n_podadas_estim += 1
            continue

        # --- Bloco 5: Fitness ---
        fitness = calcular_fitness(df_base, df_mco_linha, df_itin_linha, dfs_estim_linha)
        stats.update(fitness)
        stats['Motivo_Poda'] = None  # sobreviveu!
        n_sobreviventes += 1
        resultados.append(stats)

    # ---- Relatório de Poda ----
    print(f'\n{"="*52}')
    print(f' RELATÓRIO DE PODA')
    print(f'{"="*52}')
    print(f'  Total sublinhas analisadas : {total:>4}')
    print(f'  Podadas — 3 dias típicos   : {n_podadas_3dias:>4}  (acum. {n_podadas_3dias})')
    acum = n_podadas_3dias + n_podadas_mco
    print(f'  Podadas — MCO insuficiente : {n_podadas_mco:>4}  (acum. {acum})')
    acum += n_podadas_itin
    print(f'  Podadas — sem itinerário   : {n_podadas_itin:>4}  (acum. {acum})')
    acum += n_podadas_estim
    print(f'  Podadas — sem estimativas  : {n_podadas_estim:>4}  (acum. {acum})')
    print(f'  SOBREVIVENTES              : {n_sobreviventes:>4}')
    print(f'{"="*52}\n')

    # ---- Montar DataFrame, normalizar, pontuar ----
    df_result = normalizar_e_pontuar(pd.DataFrame(resultados))

    # ---- Top 10 ----
    mask_sobrev = df_result['Motivo_Poda'].isna()
    if mask_sobrev.sum() == 0:
        print('[AVISO] Nenhuma sublinha sobreviveu à poda. Revise os thresholds.')
    else:
        df_top = df_result[mask_sobrev].sort_values('Score_Final_Qualidade', ascending=False)
        print(' TOP 10 CANDIDATAS:')
        cols_show = [
            'Linha', 'Tipo', 'Score_Final_Qualidade',
            'Taxa_Correspondencia_Pontos', 'Taxa_Completude_MCO',
            'Fator_Pico', 'Ano_Mais_Recente',
        ]
        cols_show = [c for c in cols_show if c in df_top.columns]
        print(df_top[cols_show].head(10).to_string(index=False))

    # ---- Salvar outputs ----
    df_result.to_csv(OUTPUT_MEGA_PLANILHA, sep=';', index=False, encoding='utf-8-sig')
    print(f'\n[SALVO] {OUTPUT_MEGA_PLANILHA}')


if __name__ == '__main__':
    processar_linhas()
