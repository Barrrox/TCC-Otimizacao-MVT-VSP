""" Calcula o tempo de viagem entre pontos adjacentes (arestas) via rateio espacial.

Dependências:
  distancia_entre_pontos.py

Entradas:
  CAMINHOS.FILE_MCO (MCO bruto, definido em PARAMETROS.py)
  CAMINHOS.DIR_DISTANCIAS_PONTOS/<linha>.csv (Grafo de distâncias)

Saídas:
  data/02_intermed/linha_linha/tempos_por_ponto/<linha>.csv

Schema da Saída:
  [Rota, PED_Origem, PED_Destino, Endereco_Origem, Endereco_Destino, Distancia_Trecho_m, Tempo_Seg_Util, Tempo_Seg_Sabado, Tempo_Seg_Domingo]

Filtros/Premissas:
  - Viagens com ocorrências, vazias (catraca=0) ou improdutivas (PC=0,3) são ignoradas no MCO
  - Tempos negativos decorrentes da virada de meia-noite são corrigidos (+24h)
  - Se um tipo de dia não tem viagens, faz fallback para a média geral da Rota

Metodologia (ADRs relacionados):
  A base MCO não possui registro de tempo por ponto, apenas saída e chegada da viagem completa. O código calcula a média de duração total das viagens de cada linha por sentido e tipo de dia. Em seguida, usando o grafo de distâncias físicas em metros (ADR 0010), ele rateia o tempo total sobre cada trecho (aresta) proporcionalmente ao seu comprimento físico em relação ao trajeto total, assumindo velocidade média constante por ciclo de viagem.
"""
import pandas as pd
import os
from PARAMETROS import CAMINHOS, LINHAS_ALVO
DIR_DISTANCIAS = CAMINHOS.DIR_DISTANCIAS_PONTOS
FILE_MCO = CAMINHOS.FILE_MCO
OUTPUT_DIR = CAMINHOS.DIR_TEMPOS_PONTOS

# Mapeamentos do MCO
MAPA_DIA = {'8': 'util', '7': 'sabado', '1': 'domingo'}
MAPA_ROTA = {'1': 'Pc1->Pc2', '2': 'Pc2->Pc1'}

def parse_tempo(t_str):
    try:
        h, m = map(int, str(t_str).split(':'))
        return h * 60 + m
    except:
        return None

def calcular_tempos_por_ponto():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    print("Carregando MCO...")
    df_mco = pd.read_csv(FILE_MCO, sep=';', dtype=str)
    df_mco.columns = df_mco.columns.str.strip()
    df_mco['LINHA'] = df_mco['LINHA'].str.strip()
    df_mco['SUBLINHA'] = df_mco['SUBLINHA'].str.strip()
    df_mco['TOTAL USUARIOS'] = pd.to_numeric(df_mco['TOTAL USUARIOS'], errors='coerce').fillna(0)
    
    for linha_id in LINHAS_ALVO:
        linha_base, sublinha_num = linha_id.split('_')
        sublinha_num = str(int(sublinha_num)) # Remover zero à esquerda
        
        print(f"\nCalculando Tempos para {linha_id}...")
        
        # 1. Filtro MCO
        df_linha = df_mco[(df_mco['LINHA'] == linha_base) & (df_mco['SUBLINHA'] == sublinha_num)].copy()
        if df_linha.empty:
            print(f"  [AVISO] Sem MCO.")
            continue
            
        mask_valida = (
            (df_linha['OCORRENCIA'].isna() | (df_linha['OCORRENCIA'].str.strip() == '')) &
            (df_linha['TOTAL USUARIOS'] > 0) &
            (df_linha['PC'].isin(['1', '2']))
        )
        df_linha = df_linha[mask_valida]
        
        # 2. Delta Tempo Total
        df_linha['Min_Saida'] = df_linha['SAIDA'].apply(parse_tempo)
        df_linha['Min_Chegada'] = df_linha['CHEGADA'].apply(parse_tempo)
        df_linha = df_linha.dropna(subset=['Min_Saida', 'Min_Chegada'])
        
        # Tratar virada de meia-noite
        df_linha.loc[df_linha['Min_Chegada'] < df_linha['Min_Saida'], 'Min_Chegada'] += 24 * 60
        df_linha['Tempo_Total_Min'] = df_linha['Min_Chegada'] - df_linha['Min_Saida']
        
        df_linha['Tipo_Dia'] = df_linha['TIPO DIA'].map(MAPA_DIA)
        df_linha['Rota'] = df_linha['PC'].map(MAPA_ROTA)
        
        # 3. Média de tempo total
        df_medias = df_linha.groupby(['Rota', 'Tipo_Dia'])['Tempo_Total_Min'].mean().reset_index()
        
        # 4. Ler distâncias (grafo)
        arq_dist = os.path.join(DIR_DISTANCIAS, f"{linha_id}.csv")
        if not os.path.exists(arq_dist):
            print(f"  [AVISO] Faltam distâncias.")
            continue
            
        df_dist = pd.read_csv(arq_dist, sep=';')
        dist_total_por_rota = df_dist.groupby('Rota')['Distancia_Trecho_m'].sum().to_dict()
        
        # 5. Rateio
        for t_dia in ['util', 'sabado', 'domingo']:
            col_name = f'Tempo_Seg_{t_dia.capitalize()}'
            df_dist[col_name] = 0.0
            
            for rota in df_dist['Rota'].unique():
                media_row = df_medias[(df_medias['Rota'] == rota) & (df_medias['Tipo_Dia'] == t_dia)]
                
                # Fallback: se não operou num domingo, usa média geral para não zerar aresta
                if media_row.empty:
                    media_row = df_medias[df_medias['Rota'] == rota]
                    if media_row.empty:
                        tempo_medio = 0
                    else:
                        tempo_medio = media_row['Tempo_Total_Min'].mean()
                else:
                    tempo_medio = media_row['Tempo_Total_Min'].iloc[0]
                    
                soma_dist = dist_total_por_rota.get(rota, 1.0)
                if soma_dist == 0: soma_dist = 1.0
                
                mask = df_dist['Rota'] == rota
                
                # Distribuindo em SEGUNDOS
                tempo_segundos = (df_dist.loc[mask, 'Distancia_Trecho_m'] / soma_dist) * (tempo_medio * 60)
                df_dist.loc[mask, col_name] = tempo_segundos.round(2)
                
        # 6. Salvar
        out_file = os.path.join(OUTPUT_DIR, f"{linha_id}.csv")
        df_dist.to_csv(out_file, sep=';', index=False)
        print(f"  [{linha_id}] Salvo em tempos_por_ponto/ com {len(df_dist)} arestas.")

if __name__ == '__main__':
    calcular_tempos_por_ponto()
