import os
import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

sys.path.append(r"C:\Users\mathe\OneDrive - UNIOESTE\TCC\Implementacao")
sys.path.append(r"C:\Users\mathe\OneDrive - UNIOESTE\TCC\Implementacao\pre_processamento\src")
from PARAMETROS import CAMINHOS, LINHAS_ALVO, TAXA_PASSO_MINUTOS, TAXA_JANELA_MINUTOS

def main():
    preproc_base = r"C:\Users\mathe\OneDrive - UNIOESTE\TCC\Implementacao\pre_processamento"
    out_base = os.path.join(preproc_base, 'output', 'comparacao_janela')
    os.makedirs(out_base, exist_ok=True)
    import pickle
    pkl_path = os.path.join(preproc_base, "data", "03_processed", "estrutura_nsga2.pkl")
    with open(pkl_path, 'rb') as f:
        estruturas = pickle.load(f)
    
    for linha in LINHAS_ALVO:
        print(f"Gerando comparacao para {linha}...")
        linha_out = os.path.join(out_base, linha)
        os.makedirs(linha_out, exist_ok=True)
        
        filepath = os.path.join(CAMINHOS.DIR_PEDS_LINHA, f"{linha}.csv")
        if not os.path.exists(filepath): continue
        
        df_base = pd.read_csv(filepath, sep=';', encoding='utf-8')
        df_base.columns = df_base.columns.str.strip()
        df_base['Rota'] = df_base['Rota'].str.strip()
        df_base['Sequencia do PED'] = pd.to_numeric(df_base['Sequencia do PED'], errors='coerce')
        
        mapa_file = os.path.join(CAMINHOS.DIR_DISTANCIAS_PONTOS, f"mapa_peds_{linha}.csv")
        if os.path.exists(mapa_file):
            df_mapa = pd.read_csv(mapa_file, sep=';')
            df_mapa['Rota'] = df_mapa['Rota'].str.strip()
            dict_mapa = df_mapa.set_index(['Rota', 'PED_Original'])['PED_Final'].to_dict()
            df_base['Sequencia do PED'] = df_base.apply(lambda row: dict_mapa.get((row['Rota'], row['Sequencia do PED']), row['Sequencia do PED']), axis=1)

        d_util = {'segunda', 'terca', 'terça', 'quarta', 'quinta', 'sexta', 'util', 'útil'}
        df_base['Tipo_Dia'] = df_base['Dia Semana'].apply(lambda x: 'util' if str(x).strip().lower() in d_util else None)
        df_dia = df_base[df_base['Tipo_Dia'] == 'util'].copy()
        if df_dia.empty: continue
        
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
        
        def calc_taxas(df, win):
            res = []
            start_key = (int(df['Minuto_Absoluto'].min()) // passo) * passo
            end_key = (int(df['Minuto_Absoluto'].max()) // passo) * passo + passo
            for key_min in range(start_key, end_key + 1, passo):
                lim_inf = key_min - (win / 2)
                lim_sup = key_min + (win / 2)
                df_win = df[(df['Minuto_Absoluto'] >= lim_inf) & (df['Minuto_Absoluto'] <= lim_sup)]
                if df_win.empty: continue
                grp = df_win.groupby(['Rota', 'Sequencia do PED']).agg({'Desembarque': 'sum', 'Saldo_Anterior': 'sum'}).reset_index()
                grp['Faixa_Horaria'] = f"{key_min // 60:02d}:{key_min % 60:02d}"
                res.append(grp)
            if not res: return pd.DataFrame()
            final = pd.concat(res, ignore_index=True)
            final['Taxa_Desembarque'] = (final['Desembarque'] / final['Saldo_Anterior'].replace(0, np.nan)).fillna(0).clip(upper=1.0)
            return final

        df_bruto = calc_taxas(df_dia, passo)
        df_suav = calc_taxas(df_dia, janela)
        
        if df_bruto.empty or df_suav.empty: continue
        
        for rota in df_bruto['Rota'].unique():
            b_rota = df_bruto[df_bruto['Rota'] == rota]
            s_rota = df_suav[df_suav['Rota'] == rota]
            
            # Media da taxa por PED (visão global do dia)
            b_mean = b_rota.groupby('Sequencia do PED')['Taxa_Desembarque'].mean().to_dict()
            s_mean = s_rota.groupby('Sequencia do PED')['Taxa_Desembarque'].mean().to_dict()
            
            # Tentar pegar a cadeia real do PKL
            seq_real = []
            if linha in estruturas['dias']['util']:
                estrut = estruturas['dias']['util'][linha]
                if estrut.ciclos:
                    # Rota 'Pc1->Pc2' geralmente eh a Ida
                    # Rota 'Pc2->Pc1' geralmente eh a Volta
                    if rota == 'Pc1->Pc2':
                        # Metade Ida
                        mid = len(estrut.ciclos[0].tabela_mestre) // 2 if estrut.rota_tipo == 'linear' else len(estrut.ciclos[0].tabela_mestre)
                        seq_real = [p.sequencia_ped for p in estrut.ciclos[0].tabela_mestre[:mid]]
                    elif rota == 'Pc2->Pc1':
                        mid = len(estrut.ciclos[0].tabela_mestre) // 2
                        seq_real = [p.sequencia_ped for p in estrut.ciclos[0].tabela_mestre[mid:]]
            
            # Fallback se não encontrar
            if not seq_real:
                seq_real = sorted(b_rota['Sequencia do PED'].unique())
            
            b_plot = []
            s_plot = []
            x_labels = []
            for i, ped in enumerate(seq_real):
                is_terminal = (i == len(seq_real) - 1)
                
                # O simulador forca 1.0 no terminal
                val_b = 1.0 if is_terminal else b_mean.get(ped, 0.0)
                val_s = 1.0 if is_terminal else s_mean.get(ped, 0.0)
                
                b_plot.append(val_b)
                s_plot.append(val_s)
                # Label do eixo x com diferenciacao se repetido
                label = f"{ped}" + ("(T)" if is_terminal else "")
                x_labels.append(label)
            
            plt.figure(figsize=(14, 6))
            x = np.arange(len(seq_real))
            width = 0.35
            plt.bar(x - width/2, b_plot, width, label='Sem Janela (Bruta)', alpha=0.7)
            plt.bar(x + width/2, s_plot, width, label='Com Janela (Suavizada 60m)', alpha=0.7)
            plt.title(f'Comparativo de Taxa (Visão do Simulador) - {linha} | {rota}')
            plt.xlabel('Pontos (Ordem na Rota)')
            plt.ylabel('Taxa de Desembarque')
            plt.xticks(range(len(seq_real)), x_labels, rotation=90, fontsize=7)
            plt.legend()
            plt.grid(True, linestyle='--', alpha=0.5)
            plt.tight_layout()
            plt.savefig(os.path.join(linha_out, f"comparacao_bruta_suavizada_{rota.replace('->', '_')}.png"), dpi=150)
            plt.close()

if __name__ == '__main__':
    main()
