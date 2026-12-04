import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# Caminhos
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT_DIR = os.path.dirname(os.path.abspath(__file__))

# Configurações das viagens
CONFIGS = [
    {
        'linha': '3030/01', 'linha_folder': '3030_01', 'data': '19/11/2015',
        'rota': 'Pc1->Pc2', 'hora': '06:00', 'faixa': '06:00', 'tipo_dia': 'util',
        'raw_file': 'movimentacao_sobe_desce_29-11-2018-001.csv'
    },
    {
        'linha': '4802A/05', 'linha_folder': '4802A_05', 'data': '20/02/2018',
        'rota': 'Pc2->Pc1', 'hora': '07:59', 'faixa': '07:50', 'tipo_dia': 'util',
        'raw_file': 'movimentacao_sobe_desce_29-11-2018-002.csv'
    },
    {
        'linha': '638/01', 'linha_folder': '638_01', 'data': '10/11/2014',
        'rota': 'Pc1->Pc2', 'hora': '06:12', 'faixa': '06:10', 'tipo_dia': 'util',
        'raw_file': 'movimentacao_sobe_desce_29-11-2018-003.csv'
    },
    {
        'linha': '8350/02', 'linha_folder': '8350_02', 'data': '21/11/2014',
        'rota': 'Pc2->Pc1', 'hora': '06:01', 'faixa': '06:00', 'tipo_dia': 'util',
        'raw_file': 'movimentacao_sobe_desce_29-11-2018-004.csv'
    }
]

def run():
    for cfg in CONFIGS:
        print(f"=====================================")
        print(f"Processando {cfg['linha']} ({cfg['data']} {cfg['hora']})")
        
        raw_path = os.path.join(BASE_DIR, 'pre_processamento', 'data', '01_raw', 'EmbarquesDesmbarques', 'Pesquisa', cfg['raw_file'])
        taxas_path = os.path.join(BASE_DIR, 'pre_processamento', 'data', '02_intermed', 'linha_linha', 'taxas_desembarque', cfg['linha_folder'], f"{cfg['tipo_dia']}.csv")
        
        out_csv = os.path.join(OUT_DIR, f"comparacao_{cfg['linha_folder']}.csv")
        out_png = os.path.join(OUT_DIR, f"aderencia_{cfg['linha_folder']}.png")
        
        print(f"Lendo bruto: {raw_path}")
        df_real = pd.read_csv(raw_path, sep=';', encoding='latin1', low_memory=False)
        df_real.columns = df_real.columns.str.strip()
        
        for col in ['Linha/SubLinha', 'Data Pesquisa', 'Rota', 'Hora Viagem']:
            df_real[col] = df_real[col].astype(str).str.strip()

        df_trip = df_real[
            (df_real['Linha/SubLinha'] == cfg['linha']) &
            (df_real['Data Pesquisa'] == cfg['data']) &
            (df_real['Rota'] == cfg['rota']) &
            (df_real['Hora Viagem'] == cfg['hora'])
        ].copy()
        
        if df_trip.empty:
            print(f"ERRO: Viagem não encontrada para {cfg['linha']}")
            continue
            
        df_trip['Sequencia do PED'] = pd.to_numeric(df_trip['Sequencia do PED'])
        df_trip = df_trip.sort_values('Sequencia do PED')
        print(f"Paradas encontradas: {len(df_trip)}")
        
        print(f"Lendo taxas: {taxas_path}")
        df_taxas = pd.read_csv(taxas_path, sep=';', encoding='utf-8-sig')
        df_taxas.columns = df_taxas.columns.str.strip()
        
        for col in ['Faixa_Horaria', 'Rota']:
            if col in df_taxas.columns:
                df_taxas[col] = df_taxas[col].astype(str).str.strip()
            
        df_taxas_trip = df_taxas[
            (df_taxas['Faixa_Horaria'] == cfg['faixa']) &
            (df_taxas['Rota'] == cfg['rota'])
        ].copy()
        
        df_taxas_trip['Sequencia do PED'] = pd.to_numeric(df_taxas_trip['Sequencia do PED'])
        
        df_merged = pd.merge(df_trip, df_taxas_trip[['Sequencia do PED', 'Taxa_Desembarque']], on='Sequencia do PED', how='left')
        df_merged['Taxa_Desembarque'] = df_merged['Taxa_Desembarque'].fillna(0.0)
        
        pass_anterior = 0.0
        resultados = []
        
        for _, row in df_merged.iterrows():
            seq = row['Sequencia do PED']
            embarque_real = float(row['Embarque'])
            desembarque_real = float(row['Desembarque'])
            ocupacao_real = float(row['Saldo'])
            taxa = float(row['Taxa_Desembarque'])
            
            desembarque_sim = pass_anterior * taxa
            ocupacao_sim = pass_anterior + embarque_real - desembarque_sim
            
            resultados.append({
                'Sequencia_Parada': seq,
                'Embarque_Real': embarque_real,
                'Embarque_Sim': embarque_real,
                'Desembarque_Real': desembarque_real,
                'Desembarque_Sim': desembarque_sim,
                'Ocupacao_Real': ocupacao_real,
                'Ocupacao_Sim': ocupacao_sim,
            })
            
            pass_anterior = ocupacao_sim
            
        df_res = pd.DataFrame(resultados)
        
        mae_ocupacao = np.mean(np.abs(df_res['Ocupacao_Real'] - df_res['Ocupacao_Sim']))
        print(f"[!] MAE {cfg['linha']}: {mae_ocupacao:.2f}")
        
        df_res.to_csv(out_csv, index=False, sep=';', decimal=',')
        
        plt.figure(figsize=(10, 6))
        plt.plot(df_res['Sequencia_Parada'], df_res['Ocupacao_Real'], marker='o', label='Real')
        plt.plot(df_res['Sequencia_Parada'], df_res['Ocupacao_Sim'], marker='x', linestyle='--', label='Simulado')
        plt.title(f"Rastreamento Lógico - {cfg['linha']} ({cfg['data']} {cfg['hora']})")
        plt.xlabel('Sequência')
        plt.ylabel('Ocupação')
        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        plt.savefig(out_png)
        plt.close()

if __name__ == '__main__':
    run()
