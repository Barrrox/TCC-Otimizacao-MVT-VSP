import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# Caminhos
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW_CSV = os.path.join(BASE_DIR, 'pre_processamento', 'data', '01_raw', 'EmbarquesDesmbarques', 'Pesquisa', 'movimentacao_sobe_desce_29-11-2018-001.csv')
TAXAS_CSV = os.path.join(BASE_DIR, 'pre_processamento', 'data', '02_intermed', 'linha_linha', 'taxas_desembarque', '3030_01', 'util.csv')
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_CSV = os.path.join(OUT_DIR, 'comparacao_3030.csv')
OUTPUT_PNG = os.path.join(OUT_DIR, 'aderencia_3030.png')

def run():
    print(f"Lendo dados brutos: {RAW_CSV}")
    df_real = pd.read_csv(RAW_CSV, sep=';', encoding='latin1', low_memory=False)
    df_real.columns = df_real.columns.str.strip()
    
    print("Filtrando viagem específica...")
    # Limpeza básica de strings
    for col in ['Linha/SubLinha', 'Data Pesquisa', 'Rota', 'Hora Viagem']:
        df_real[col] = df_real[col].astype(str).str.strip()

    df_trip = df_real[
        (df_real['Linha/SubLinha'] == '3030/01') &
        (df_real['Data Pesquisa'] == '19/11/2015') &
        (df_real['Rota'] == 'Pc1->Pc2') &
        (df_real['Hora Viagem'] == '06:00')
    ].copy()
    
    df_trip['Sequencia do PED'] = pd.to_numeric(df_trip['Sequencia do PED'])
    df_trip = df_trip.sort_values('Sequencia do PED')
    
    print(f"Viagem isolada com {len(df_trip)} paradas.")
    
    print(f"Lendo taxas calculadas: {TAXAS_CSV}")
    df_taxas = pd.read_csv(TAXAS_CSV, sep=';', encoding='utf-8-sig')
    df_taxas.columns = df_taxas.columns.str.strip()
    
    for col in ['Faixa_Horaria', 'Rota']:
        if col in df_taxas.columns:
            df_taxas[col] = df_taxas[col].astype(str).str.strip()
        
    df_taxas_trip = df_taxas[
        (df_taxas['Faixa_Horaria'] == '06:00') &
        (df_taxas['Rota'] == 'Pc1->Pc2')
    ].copy()
    
    df_taxas_trip['Sequencia do PED'] = pd.to_numeric(df_taxas_trip['Sequencia do PED'])
    
    # Mesclar datasets
    df_merged = pd.merge(df_trip, df_taxas_trip[['Sequencia do PED', 'Taxa_Desembarque']], on='Sequencia do PED', how='left')
    df_merged['Taxa_Desembarque'] = df_merged['Taxa_Desembarque'].fillna(0.0)
    
    pass_anterior = 0.0
    resultados = []
    
    print("Iniciando simulação física...")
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
    print(f"\n[!] MAE da Ocupação: {mae_ocupacao:.2f} passageiros\n")
    
    df_res.to_csv(OUTPUT_CSV, index=False, sep=';', decimal=',')
    print(f"Salvo CSV: {OUTPUT_CSV}")
    
    plt.figure(figsize=(10, 6))
    plt.plot(df_res['Sequencia_Parada'], df_res['Ocupacao_Real'], marker='o', label='Real')
    plt.plot(df_res['Sequencia_Parada'], df_res['Ocupacao_Sim'], marker='x', linestyle='--', label='Simulado (Math Base)')
    plt.title('Rastreamento Lógico - Ocupação Linha 3030/01 (19/11/15 06h)')
    plt.xlabel('Ponto (Sequência)')
    plt.ylabel('Ocupação (Passageiros)')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(OUTPUT_PNG)
    print(f"Salvo Gráfico: {OUTPUT_PNG}")

if __name__ == '__main__':
    run()
