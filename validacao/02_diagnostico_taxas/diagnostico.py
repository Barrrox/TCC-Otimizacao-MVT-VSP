import sys
import os
import pandas as pd
import numpy as np

sys.path.append(r"C:\Users\mathe\OneDrive - UNIOESTE\TCC\Implementacao")
sys.path.append(r"C:\Users\mathe\OneDrive - UNIOESTE\TCC\Implementacao\pre_processamento\src")
from PARAMETROS import CAMINHOS, LINHAS_ALVO, TAXA_PASSO_MINUTOS, TAXA_JANELA_MINUTOS
from shared.classes import LinhaData, CicloData, PEDData

# Funcoes baseadas no taxas_desembarque.py original
DIAS_UTIL = {'segunda', 'terca', 'terça', 'quarta', 'quinta', 'sexta', 'util', 'útil'}

def determinar_tipo_dia(dia_str):
    d = str(dia_str).strip().lower()
    if d in DIAS_UTIL: return 'util'
    return None

def main():
    print("Iniciando Diagnóstico Numérico...")
    
    # Vamos armazenar estatisticas
    stats_item3 = []
    stats_item4 = []
    stats_item5 = []
    
    for linha in LINHAS_ALVO:
        filepath = os.path.join(CAMINHOS.DIR_PEDS_LINHA, f"{linha}.csv")
        if not os.path.exists(filepath): continue
        
        df_base = pd.read_csv(filepath, sep=';', encoding='utf-8')
        df_base.columns = df_base.columns.str.strip()
        df_base['Rota'] = df_base['Rota'].str.strip()
        df_base['Sequencia do PED'] = pd.to_numeric(df_base['Sequencia do PED'], errors='coerce')
        
        # Mapeamento
        mapa_file = os.path.join(CAMINHOS.DIR_DISTANCIAS_PONTOS, f"mapa_peds_{linha}.csv")
        if os.path.exists(mapa_file):
            df_mapa = pd.read_csv(mapa_file, sep=';')
            df_mapa['Rota'] = df_mapa['Rota'].str.strip()
            dict_mapa = df_mapa.set_index(['Rota', 'PED_Original'])['PED_Final'].to_dict()
            df_base['Sequencia do PED'] = df_base.apply(lambda row: dict_mapa.get((row['Rota'], row['Sequencia do PED']), row['Sequencia do PED']), axis=1)

        df_base['Tipo_Dia'] = df_base['Dia Semana'].apply(determinar_tipo_dia)
        df_dia = df_base[df_base['Tipo_Dia'] == 'util'].copy()
        if df_dia.empty: continue
        
        # Limpeza
        df_dia['Sequencia do PED'] = pd.to_numeric(df_dia['Sequencia do PED'], errors='coerce')
        df_dia['Desembarque']      = pd.to_numeric(df_dia['Desembarque'], errors='coerce').fillna(0)
        df_dia['Saldo']            = pd.to_numeric(df_dia['Saldo'], errors='coerce').fillna(0)
        df_dia = df_dia.dropna(subset=['Sequencia do PED', 'Hora Viagem'])
        df_dia = df_dia.sort_values(by=['Data Pesquisa', 'Rota', 'Hora Viagem', 'Sequencia do PED'])
        df_dia['Saldo_Anterior'] = df_dia.groupby(['Data Pesquisa', 'Rota', 'Hora Viagem'])['Saldo'].shift(1).fillna(0)
        
        def parse_time(time_str):
            parts = str(time_str).strip().split(':')
            if len(parts) >= 2: return int(parts[0]) * 60 + int(parts[1])
            return 0
            
        df_dia['Minuto_Absoluto'] = df_dia['Hora Viagem'].apply(parse_time)
        
        passo = TAXA_PASSO_MINUTOS
        janela = TAXA_JANELA_MINUTOS
        
        # Função para calcular taxas com uma dada janela
        def calc_taxas(df, win):
            res = []
            start_key = (int(df['Minuto_Absoluto'].min()) // passo) * passo
            end_key = (int(df['Minuto_Absoluto'].max()) // passo) * passo + passo
            for key_min in range(start_key, end_key + 1, passo):
                lim_inf = key_min - (win / 2)
                lim_sup = key_min + (win / 2)
                df_win = df[(df['Minuto_Absoluto'] >= lim_inf) & (df['Minuto_Absoluto'] <= lim_sup)]
                if df_win.empty: continue
                grp = df_win.groupby(['Rota', 'Sequencia do PED']).agg({
                    'Desembarque': 'sum',
                    'Saldo_Anterior': 'sum'
                }).reset_index()
                grp['Faixa_Horaria'] = f"{key_min // 60:02d}:{key_min % 60:02d}"
                res.append(grp)
            if not res: return pd.DataFrame()
            final = pd.concat(res, ignore_index=True)
            final['Taxa_Desembarque'] = (final['Desembarque'] / final['Saldo_Anterior'].replace(0, np.nan)).fillna(0).clip(upper=1.0)
            return final

        # Bruta (janela = passo) e Suavizada (janela = janela)
        df_bruto = calc_taxas(df_dia, passo)
        df_suav = calc_taxas(df_dia, janela)
        
        # Merge para comparar
        if df_bruto.empty or df_suav.empty: continue
        comp = pd.merge(df_suav, df_bruto, on=['Faixa_Horaria', 'Rota', 'Sequencia do PED'], suffixes=('_suav', '_bruto'))
        
        # Item 3: Contaminação do penúltimo ponto
        for rota in comp['Rota'].unique():
            rot_data = comp[comp['Rota'] == rota]
            seqs = sorted(rot_data['Sequencia do PED'].unique())
            if len(seqs) >= 2:
                penultimo = seqs[-2]
                pen_data = rot_data[rot_data['Sequencia do PED'] == penultimo]
                if not pen_data.empty:
                    diff = np.abs(pen_data['Taxa_Desembarque_suav'] - pen_data['Taxa_Desembarque_bruto']).mean()
                    stats_item3.append({'Linha': linha, 'Rota': rota, 'Diff_Media_Penultimo': diff})
        
        # Item 4: Zeros reais vs esparsidade
        zeros_suav = df_suav[df_suav['Taxa_Desembarque'] == 0.0]
        if not zeros_suav.empty:
            limiar = 5 # 5 passageiros de saldo acumulado na janela inteira
            zeros_reais = len(zeros_suav[zeros_suav['Saldo_Anterior'] >= limiar])
            zeros_espars = len(zeros_suav[zeros_suav['Saldo_Anterior'] < limiar])
            stats_item4.append({'Linha': linha, 'Total Zeros': len(zeros_suav), 'Zeros Reais (Saldo>=5)': zeros_reais, 'Zeros Esparsos (Saldo<5)': zeros_espars})
            
        # Item 5: Comparação ponderada nas células comuns
        if not comp.empty:
            # Media simples
            mean_bruto = comp['Taxa_Desembarque_bruto'].mean()
            mean_suav = comp['Taxa_Desembarque_suav'].mean()
            # Media ponderada pelo saldo
            sum_saldo_bruto = comp['Saldo_Anterior_bruto'].sum()
            sum_saldo_suav = comp['Saldo_Anterior_suav'].sum()
            
            mean_bruto_pond = (comp['Taxa_Desembarque_bruto'] * comp['Saldo_Anterior_bruto']).sum() / sum_saldo_bruto if sum_saldo_bruto > 0 else 0
            mean_suav_pond = (comp['Taxa_Desembarque_suav'] * comp['Saldo_Anterior_suav']).sum() / sum_saldo_suav if sum_saldo_suav > 0 else 0
                
            std_bruto = comp['Taxa_Desembarque_bruto'].std()
            std_suav = comp['Taxa_Desembarque_suav'].std()
            
            p_bruto = np.percentile(comp['Taxa_Desembarque_bruto'], [5, 25, 50, 75, 95])
            p_suav = np.percentile(comp['Taxa_Desembarque_suav'], [5, 25, 50, 75, 95])
            
            stats_item5.append({
                'Linha': linha,
                'N_Celulas': len(comp),
                'Media_Simples (B / S)': f"{mean_bruto:.4f} / {mean_suav:.4f}",
                'Media_Pond (B / S)': f"{mean_bruto_pond:.4f} / {mean_suav_pond:.4f}",
                'Std (B / S)': f"{std_bruto:.4f} / {std_suav:.4f}",
                'p50 (B / S)': f"{p_bruto[2]:.4f} / {p_suav[2]:.4f}",
                'p95 (B / S)': f"{p_bruto[4]:.4f} / {p_suav[4]:.4f}"
            })

    # Item 6: Conservação de Fluxo Lendo o PKL
    import pickle
    pkl_path = r"C:\Users\mathe\OneDrive - UNIOESTE\TCC\Implementacao\pre_processamento\data\03_processed\estrutura_nsga2.pkl"
    stats_item6 = []
    if os.path.exists(pkl_path):
        with open(pkl_path, 'rb') as f:
            estruturas = pickle.load(f)
        for linha, estrut in estruturas['dias']['util'].items():
            divergencias = []
            residuos = []
            for ciclo in estrut.ciclos:
                emb_total = 0
                des_esperado = 0
                carga = 0
                for i, p in enumerate(ciclo.tabela_mestre):
                    emb_total += p.embarques
                    des = carga * p.taxa_desembarque
                    des_esperado += des
                    carga = carga + p.embarques - des
                    # antes do terminal (se iter == len-2)
                    if i == len(ciclo.tabela_mestre) - 2:
                        residuos.append(carga)
                divergencias.append(emb_total - des_esperado)
            if divergencias:
                stats_item6.append({
                    'Linha': linha,
                    'Viagens': len(divergencias),
                    'Erro_Media': np.mean(divergencias),
                    'Erro_Max': np.max(np.abs(divergencias)),
                    'Carga_Residual_Media_Pre_Terminal': np.mean(residuos)
                })

    print("\n--- ITEM 3: Contaminação do Penúltimo Ponto ---")
    for r in stats_item3: print(r)
    print("\n--- ITEM 4: Zeros (Limiar Saldo = 5) ---")
    for r in stats_item4: 
        pct = r['Zeros Reais (Saldo>=5)'] / r['Total Zeros'] * 100
        print(f"{r['Linha']}: {r['Total Zeros']} zeros -> Reais: {r['Zeros Reais (Saldo>=5)']} ({pct:.1f}%), Esparsos: {r['Zeros Esparsos (Saldo<5)']}")
    print("\n--- ITEM 5: Comparação Bruta vs Suavizada ---")
    for r in stats_item5: print(r)
    print("\n--- ITEM 6: Conservação de Fluxo (Estado Atual) ---")
    for r in stats_item6: print(r)

if __name__ == '__main__':
    main()
