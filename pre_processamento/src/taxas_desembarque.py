""" Calcula as taxas históricas de desembarque por ponto, rota e faixa horária.

Dependências:
  Nenhuma script antecedente obrigatório, mas consome saídas de Map Matching (distancia_entre_pontos.py).

Entradas:
  CAMINHOS.DIR_PEDS_LINHA/<linha>.csv (Base histórica de Sobe/Desce)
  CAMINHOS.DIR_DISTANCIAS_PONTOS/mapa_peds_<linha>.csv (Dicionário De/Para)

Saídas:
  data/02_intermed/linha_linha/taxas_desembarque/<linha>/<tipo_dia>.csv

Schema da Saída:
  [Faixa_Horaria, Rota, Sequencia do PED, Endereco do PED, Taxa_Desembarque, Desembarque, Saldo_Anterior]

Filtros/Premissas:
  - Consome dicionário "De/Para" de PEDs (Map Matching)
  - Taxa limitada ao teto de 1.0 (100% de esvaziamento)
  - Divisões por zero resultam em taxa 0.0

Metodologia (ADRs relacionados):
  Lê a base amostral de passageiros (Sobe/Desce). Aplica a correção topológica agrupando PEDs (ADR 0006/0007). Em seguida, calcula a probabilidade de um passageiro descer no ponto X dado que ele já estava no ônibus (Saldo Anterior). A agregação é feita somando todos os eventos do mesmo ponto na mesma hora histórica antes de dividir, criando uma média ponderada robusta contra pontos com poucas amostras.
"""

import pandas as pd
import numpy as np
import os
from PARAMETROS import CAMINHOS, LINHAS_ALVO

# Linhas finais selecionadas para o TCC (ADR 0001)

INPUT_DIR = CAMINHOS.DIR_PEDS_LINHA
OUTPUT_BASE_DIR = 'data/02_intermed/linha_linha/taxas_desembarque'

# Dicionários para mapear os tipos de dia
DIAS_UTIL = {'segunda', 'terca', 'terça', 'quarta', 'quinta', 'sexta', 'util', 'útil'}
DIAS_SAB  = {'sabado', 'sábado'}
DIAS_DOM  = {'domingo'}

def determinar_tipo_dia(dia_str):
    d = str(dia_str).strip().lower()
    if d in DIAS_UTIL: return 'util'
    if d in DIAS_SAB:  return 'sabado'
    if d in DIAS_DOM:  return 'domingo'
    return None

def calcular_taxas(df, tipo_dia, linha_id, terminais):
    # Converter colunas numéricas
    df['Sequencia do PED'] = pd.to_numeric(df['Sequencia do PED'], errors='coerce')
    df['Desembarque']      = pd.to_numeric(df['Desembarque'], errors='coerce').fillna(0)
    df['Saldo']            = pd.to_numeric(df['Saldo'], errors='coerce').fillna(0)
    
    # Excluir dados inválidos de sequencia
    df = df.dropna(subset=['Sequencia do PED', 'Hora Viagem'])
    
    # === DEBUG SOLICITADO: Printar frequência de cada horário ===
    # Conta em quantos dias diferentes ('Data Pesquisa') cada 'Hora Viagem' aparece
    freq_horarios = df.groupby('Hora Viagem')['Data Pesquisa'].nunique().sort_index()
    print(f"\n  [DEBUG] {linha_id} - {tipo_dia.upper()}: Contagem de dias por Horário (Hora Viagem):")
    # Para não poluir muito a tela se houver dezenas de horários, agrupamos a exibição
    print(f"  Total de horários distintos: {len(freq_horarios)}")
    print(freq_horarios.to_string())
    print("  " + "-"*40)
    
    # 1. Ordenar dataframe para respeitar o encadeamento físico de cada viagem individual
    df = df.sort_values(by=['Data Pesquisa', 'Rota', 'Hora Viagem', 'Sequencia do PED'])
    
    # 2. Criar coluna 'Saldo_Anterior' isolando cada viagem exata
    df['Saldo_Anterior'] = df.groupby(['Data Pesquisa', 'Rota', 'Hora Viagem'])['Saldo'].shift(1).fillna(0)
    
    # Converter 'Hora Viagem' para minutos absolutos
    def parse_time(time_str):
        parts = str(time_str).strip().split(':')
        if len(parts) >= 2:
            return int(parts[0]) * 60 + int(parts[1])
        return 0
        
    df['Minuto_Absoluto'] = df['Hora Viagem'].apply(parse_time)
    
    from PARAMETROS import TAXA_PASSO_MINUTOS, TAXA_JANELA_MINUTOS
    passo = TAXA_PASSO_MINUTOS
    janela = TAXA_JANELA_MINUTOS
    
    resultados_janelas = []
    min_time = int(df['Minuto_Absoluto'].min())
    max_time = int(df['Minuto_Absoluto'].max())
    
    start_key = (min_time // passo) * passo
    end_key = (max_time // passo) * passo + passo
    
    for key_min in range(start_key, end_key + 1, passo):
        # Limites da janela (centrada)
        lim_inf = key_min - (janela / 2)
        lim_sup = key_min + (janela / 2)
        
        # Filtra viagens que caem nessa janela
        df_janela = df[(df['Minuto_Absoluto'] >= lim_inf) & (df['Minuto_Absoluto'] <= lim_sup)]
        
        if df_janela.empty:
            continue
            
        # Agrupa por Rota e Sequencia do PED (somando passageiros para compor a taxa ponderada)
        agrupado_janela = df_janela.groupby(['Rota', 'Sequencia do PED']).agg({
            'Desembarque': 'sum',
            'Saldo_Anterior': 'sum',
            'Endereco do PED': 'first'
        }).reset_index()
        
        # Formata a chave para HH:MM
        hh = f"{key_min // 60:02d}"
        mm = f"{key_min % 60:02d}"
        agrupado_janela['Faixa_Horaria'] = f"{hh}:{mm}"
        
        resultados_janelas.append(agrupado_janela)
        
    if not resultados_janelas:
        print(f"  [{linha_id} - {tipo_dia}] -> Sem dados após aplicar janelas.")
        return
        
    agrupado = pd.concat(resultados_janelas, ignore_index=True)
    
    # 4. Calcular a Taxa Final
    # Tratar divisão por zero usando numpy/pandas
    agrupado['Taxa_Desembarque'] = (
        agrupado['Desembarque']
        .div(agrupado['Saldo_Anterior'].replace(0, np.nan))
        .fillna(0)
    )
    
    # Arredondar para ficar apresentável (ex: 4 casas decimais)
    agrupado['Taxa_Desembarque'] = agrupado['Taxa_Desembarque'].round(4)
    
    # Reindexar para garantir que o terminal existe em todas as faixas horárias daquela rota
    faixas = agrupado['Faixa_Horaria'].unique()
    rotas = agrupado['Rota'].unique()
    novos_terminais = []
    
    for r in rotas:
        t = terminais.get(r)
        if t is not None:
            for f in faixas:
                mask = (agrupado['Faixa_Horaria'] == f) & (agrupado['Rota'] == r) & (agrupado['Sequencia do PED'] == t)
                if not mask.any():
                    # Obter endereço do terminal de algum registro, se possível
                    ender_serie = df[(df['Rota'] == r) & (df['Sequencia do PED'] == t)]['Endereco do PED']
                    ender = ender_serie.iloc[0] if not ender_serie.empty else 'Terminal Forcado'
                    novos_terminais.append({
                        'Faixa_Horaria': f,
                        'Rota': r,
                        'Sequencia do PED': t,
                        'Endereco do PED': ender,
                        'Desembarque': 0.0,
                        'Saldo_Anterior': 0.0,
                        'Taxa_Desembarque': 0.0 # Sem forcing, apenas preenchimento para garantir formato
                    })
                    
    if novos_terminais:
        agrupado = pd.concat([agrupado, pd.DataFrame(novos_terminais)], ignore_index=True)

    # Garantir que a taxa não passe de 1.0 (anomalias de dados) para os demais pontos
    agrupado['Taxa_Desembarque'] = agrupado['Taxa_Desembarque'].clip(upper=1.0)
    
    # 5. Salvar resultado
    out_dir = os.path.join(OUTPUT_BASE_DIR, linha_id)
    os.makedirs(out_dir, exist_ok=True)
    
    out_file = os.path.join(out_dir, f'{tipo_dia}.csv')
    cols_out = ['Faixa_Horaria', 'Rota', 'Sequencia do PED', 'Endereco do PED', 'Taxa_Desembarque', 'Desembarque', 'Saldo_Anterior']
    agrupado[cols_out].to_csv(out_file, sep=';', index=False, encoding='utf-8-sig')
    
    print(f"  [{linha_id} - {tipo_dia}] -> Salvo com {len(agrupado)} pontos.")

def main():
    print("Iniciando cálculo das taxas de desembarque...")
    os.makedirs(OUTPUT_BASE_DIR, exist_ok=True)
    
    for linha in LINHAS_ALVO:
        filepath = os.path.join(INPUT_DIR, f"{linha}.csv")
        if not os.path.exists(filepath):
            print(f"[ERRO] Arquivo não encontrado: {filepath}")
            continue
            
        print(f"\nProcessando linha {linha}...")
        df_base = pd.read_csv(filepath, sep=';', encoding='utf-8')
        df_base.columns = df_base.columns.str.strip()
        df_base['Rota'] = df_base['Rota'].str.strip()
        df_base['Sequencia do PED'] = pd.to_numeric(df_base['Sequencia do PED'], errors='coerce')
        
        # Mapeamento de Agrupamento Espacial (ADR 0007 e 0008)
        mapa_file = os.path.join(CAMINHOS.DIR_DISTANCIAS_PONTOS, f"mapa_peds_{linha}.csv")
        
        # Encontrar terminal ANTES do mapeamento
        terminais_orig = df_base.groupby('Rota')['Sequencia do PED'].max().to_dict()
        terminais = terminais_orig.copy()
        
        if os.path.exists(mapa_file):
            df_mapa = pd.read_csv(mapa_file, sep=';')
            df_mapa['Rota'] = df_mapa['Rota'].str.strip()
            df_mapa['PED_Original'] = pd.to_numeric(df_mapa['PED_Original'], errors='coerce')
            df_mapa['PED_Final'] = pd.to_numeric(df_mapa['PED_Final'], errors='coerce')
            
            dict_mapa = df_mapa.set_index(['Rota', 'PED_Original'])['PED_Final'].to_dict()
            
            # Mapear os terminais originais para o PED_Final
            terminais = {rota: dict_mapa.get((rota, max_seq), max_seq) for rota, max_seq in terminais_orig.items()}
            
            def map_ped(row):
                key = (row['Rota'], row['Sequencia do PED'])
                return dict_mapa.get(key, row['Sequencia do PED'])
                
            df_base['Sequencia do PED'] = df_base.apply(map_ped, axis=1)
            print(f"  [MAP] {len(dict_mapa)} regras 'De/Para' aplicadas para conservar demanda.")
        
        # Mapear o tipo de dia
        df_base['Tipo_Dia'] = df_base['Dia Semana'].apply(determinar_tipo_dia)
        
        # Iterar sobre cada tipo de dia disponível na base da linha (apenas util)
        for tipo_dia in ['util']:
            df_dia = df_base[df_base['Tipo_Dia'] == tipo_dia].copy()
            if df_dia.empty:
                print(f"  [{linha} - {tipo_dia}] -> Sem dados.")
            else:
                calcular_taxas(df_dia, tipo_dia, linha, terminais)
                
    print("\nProcesso finalizado!")

if __name__ == '__main__':
    main()