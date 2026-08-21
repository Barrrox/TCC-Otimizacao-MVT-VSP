""" Extrai e consolida as estimativas horárias de embarque da Prefeitura.

Dependências:
  Nenhuma script antecedente obrigatório, mas consome saídas de Map Matching (distancia_entre_pontos.py).

Entradas:
  CAMINHOS.DIR_ESTIMATIVAS/embarque_por_ped-siu-sublinha_*.csv (1 dia típico por tipo de dia)
  CAMINHOS.DIR_DISTANCIAS_PONTOS/mapa_peds_<linha>.csv (Dicionário De/Para)

Saídas:
  data/02_intermed/linha_linha/estimativas_linha/<linha>/<tipo_dia>.csv
  
Schema da Saída:
  [Rota, Seq, 0, 1, 2, ..., 23, Total_Geral]  (Onde 0..23 são as horas do dia, valores = embarques)

Filtros/Premissas:
  - Consome o dicionário "De/Para" de PEDs (Map Matching)
  - Transfere embarques do último PED para o primeiro (ADR 0017)
  - Ignora colunas não numéricas nas estimativas horárias

Metodologia (ADRs relacionados):
  Lê os embarques estimados por ponto (PED). Aplica a correção topológica agrupando PEDs colidentes e fundindo suas demandas (ADR 0006/0007). Em seguida, move a demanda marginal registrada no terminal de chegada para o terminal de partida (ADR 0017), garantindo que passageiros aguardando a próxima viagem não gerem um pico de carga no fim da viagem atual. O resultado é agrupado por rota e PED corrigido.
"""
import pandas as pd
import os
from PARAMETROS import CAMINHOS, LINHAS_ALVO

FILE_ESTIMATIVAS = {
    'util': f'{CAMINHOS.DIR_ESTIMATIVAS}/embarque_por_ped-siu-sublinha_20240508.csv',
    'sabado': f'{CAMINHOS.DIR_ESTIMATIVAS}/embarque_por_ped-siu-sublinha_20240504.csv',
    'domingo': f'{CAMINHOS.DIR_ESTIMATIVAS}/embarque_por_ped-siu-sublinha_20240505.csv',
}

OUTPUT_BASE_DIR = 'data/02_intermed/linha_linha/estimativas_linha'
DIR_MAPAS = CAMINHOS.DIR_DISTANCIAS_PONTOS

def normaliza_sublinha(val):
    try:
        return str(int(str(val).strip()))
    except ValueError:
        return str(val).strip()

def main():
    os.makedirs(OUTPUT_BASE_DIR, exist_ok=True)
    print("Iniciando extração de estimativas por linha...")
    
    dfs_brutos : dict[str, pd.DataFrame] = {}
    for tipo_dia, path in FILE_ESTIMATIVAS.items():
        if os.path.exists(path):
            print(f"Lendo base bruta: {tipo_dia}")
            df = pd.read_csv(path, sep=';', encoding='latin1', dtype=str)
            df.columns = df.columns.str.strip()
            df['LINHA'] = df['LINHA'].str.strip()
            df['SUBLINHA'] = df['SUBLINHA'].apply(normaliza_sublinha)
            df['PC'] = df['PC'].str.strip()
            dfs_brutos[tipo_dia] = df
        else:
            print(f"[ERRO] Base não encontrada: {path}")
            
    colunas_horas = [str(i) for i in range(24)]
    
    for linha_id in LINHAS_ALVO:
        print(f"\nProcessando {linha_id}...")
        linha_base, sublinha_num = linha_id.split('_')
        sublinha_num = normaliza_sublinha(sublinha_num)
        
        mapa_file = os.path.join(DIR_MAPAS, f"mapa_peds_{linha_id}.csv")
        dict_mapa = {}
        if os.path.exists(mapa_file):
            df_mapa = pd.read_csv(mapa_file, sep=';')
            df_mapa['Rota'] = df_mapa['Rota'].str.strip()
            dict_mapa = df_mapa.set_index(['Rota', 'PED_Original'])['PED_Final'].to_dict()
        else:
            print(f"  [AVISO] Mapa De/Para não encontrado.")
            
        out_dir = os.path.join(OUTPUT_BASE_DIR, linha_id)
        os.makedirs(out_dir, exist_ok=True)
        
        for tipo_dia, df_bruto in dfs_brutos.items():
            mask = (df_bruto['LINHA'] == linha_base) & (df_bruto['SUBLINHA'] == sublinha_num)
            df_linha : pd.DataFrame = df_bruto[mask].copy()
            
            if df_linha.empty:
                print(f"  [{tipo_dia}] Sem dados de estimativa.")
                continue
                
            df_linha['Seq'] = pd.to_numeric(df_linha['Seq'], errors='coerce')
            
            def padroniza_rota(pc_val):
                pc_str = str(pc_val).strip()
                if pc_str == '1': return 'Pc1->Pc2'
                if pc_str == '2': return 'Pc2->Pc1'
                return pc_str
                
            df_linha['Rota'] = df_linha['PC'].apply(padroniza_rota)
            
            # Ordena
            df_linha = df_linha.sort_values(['Rota', 'Seq'])
            
            # Aplica conservação de passageiros nos pontos
            if dict_mapa:
                def aplica_mapa(row):
                    key = (row['Rota'], row['Seq'])
                    return dict_mapa.get(key, row['Seq'])
                df_linha['Seq'] = df_linha.apply(aplica_mapa, axis=1)
                
            # Transferir embarques do último PED para o primeiro por rota.
            # O terminal de chegada é fisicamente o terminal de partida;
            # embarques registrados lá pertencem ao início da viagem.
            for rota in df_linha['Rota'].unique():
                mask_rota = df_linha['Rota'] == rota
                seqs = df_linha.loc[mask_rota, 'Seq']
                ultimo = seqs.max()
                primeiro = seqs.min()
                if ultimo != primeiro:
                    df_linha.loc[mask_rota & (df_linha['Seq'] == ultimo), 'Seq'] = primeiro
                
            for col in colunas_horas:
                if col in df_linha.columns:
                    # Tratar valores que podem ter vírgula no BR
                    df_linha[col] = pd.to_numeric(df_linha[col].astype(str).str.replace(',', '.'), errors='coerce').fillna(0)
                    
            cols_to_sum = [c for c in colunas_horas if c in df_linha.columns]
            
            df_agrupado = df_linha.groupby(['Rota', 'Seq'])[cols_to_sum].sum().reset_index()
            df_agrupado['Total_Geral'] = df_agrupado[cols_to_sum].sum(axis=1)
            
            out_file = os.path.join(out_dir, f"{tipo_dia}.csv")
            df_agrupado.to_csv(out_file, sep=';', index=False, encoding='utf-8-sig')
            print(f"  [{tipo_dia}] Salvo com {len(df_agrupado)} pontos unificados.")
            
    print("\nProcesso finalizado!")

if __name__ == '__main__':
    main()
