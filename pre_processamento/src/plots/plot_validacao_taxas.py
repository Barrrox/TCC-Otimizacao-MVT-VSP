import os
import sys
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import pickle

sys.path.append(r"C:\Users\mathe\OneDrive - UNIOESTE\TCC\Implementacao")
sys.path.append(r"C:\Users\mathe\OneDrive - UNIOESTE\TCC\Implementacao\pre_processamento\src")
from PARAMETROS import CAMINHOS, LINHAS_ALVO
from shared.classes import LinhaData, CicloData, PEDData

def main():
    preproc_base = r"C:\Users\mathe\OneDrive - UNIOESTE\TCC\Implementacao\pre_processamento"
    out_base = os.path.join(preproc_base, 'output', 'validacao_taxas')
    os.makedirs(out_base, exist_ok=True)
    
    csv_dir = os.path.join(preproc_base, "data", "02_intermed", "linha_linha", "taxas_desembarque")
    
    # 1. Carregar PKL para perfis de carga
    pkl_path = os.path.join(preproc_base, "data", "03_processed", "estrutura_nsga2.pkl")
    with open(pkl_path, 'rb') as f:
        estruturas = pickle.load(f)
        
    for linha in LINHAS_ALVO:
        print(f"Gerando plots para {linha}...")
        linha_out = os.path.join(out_base, linha)
        os.makedirs(linha_out, exist_ok=True)
        
        # Ler arquivo com janela (suavizado)
        csv_suav = os.path.join(csv_dir, linha, "util.csv")
        if not os.path.exists(csv_suav): continue
        df = pd.read_csv(csv_suav, sep=';')
        
        rotas = df['Rota'].unique()
        for rota in rotas:
            df_rota = df[df['Rota'] == rota].copy()
            
            # Ordenar faixas horárias
            def to_min(x):
                h, m = map(int, x.split(':'))
                return h * 60 + m
            df_rota['Minuto'] = df_rota['Faixa_Horaria'].apply(to_min)
            df_rota = df_rota.sort_values(by=['Minuto', 'Sequencia do PED'])
            
            # --- 1. Heatmap ---
            pivot_taxa = df_rota.pivot(index='Faixa_Horaria', columns='Sequencia do PED', values='Taxa_Desembarque')
            pivot_taxa = pivot_taxa.sort_index(key=lambda x: x.map(to_min))
            
            plt.figure(figsize=(16, 8))
            sns.heatmap(pivot_taxa, cmap="YlOrRd", vmin=0, vmax=1.0, cbar_kws={'label': 'Taxa de Desembarque'})
            plt.title(f'Heatmap de Taxas Suavizadas - {linha} | {rota}')
            plt.xlabel('Sequência do Ponto (PED)')
            plt.ylabel('Faixa Horária')
            plt.tight_layout()
            plt.savefig(os.path.join(linha_out, f"heatmap_taxas_{rota.replace('->', '_')}.png"), dpi=150)
            plt.close()
            
            # --- 4. Confiança (Saldo_Anterior) ---
            pivot_saldo = df_rota.pivot(index='Faixa_Horaria', columns='Sequencia do PED', values='Saldo_Anterior')
            pivot_saldo = pivot_saldo.sort_index(key=lambda x: x.map(to_min))
            
            plt.figure(figsize=(16, 8))
            import matplotlib.colors as mcolors
            sns.heatmap(pivot_saldo, cmap="Blues", norm=mcolors.LogNorm(vmin=1, vmax=pivot_saldo.max().max()+1), 
                        cbar_kws={'label': 'Saldo Anterior (Passageiros no Ônibus)'})
            plt.title(f'Heatmap de Confiança (Saldo Anterior) - {linha} | {rota}')
            plt.xlabel('Sequência do Ponto (PED)')
            plt.ylabel('Faixa Horária')
            plt.tight_layout()
            plt.savefig(os.path.join(linha_out, f"heatmap_confianca_{rota.replace('->', '_')}.png"), dpi=150)
            plt.close()
            
        # --- 5. Perfil de Carga (Simulação a partir do PKL) ---
        if linha in estruturas['dias']['util']:
            estrut = estruturas['dias']['util'][linha]
            ciclos = estrut.ciclos
            import numpy as np
            def plota_perfil(c_list, label, color, offset):
                if not c_list: return
                ciclo = c_list[0]
                carga = 0
                cargas = []
                peds = []
                for idx, p in enumerate(ciclo.tabela_mestre):
                    carga = carga + p.embarques
                    des = carga * p.taxa_desembarque
                    carga = carga - des
                    cargas.append(carga)
                    peds.append(str(p.sequencia_ped) + ('' if idx < len(ciclo.tabela_mestre)/2 else ' (v)'))
                x = np.arange(len(peds))
                plt.bar(x + offset, cargas, width=0.35, label=f'{label} (Saída: {ciclo.faixa_horaria_key})', color=color)
                return peds

            pico = [c for c in ciclos if 420 <= c.hora_saida_min <= 480]
            vale = [c for c in ciclos if 720 <= c.hora_saida_min <= 840]
            
            plt.figure(figsize=(16, 6))
            peds_labels = plota_perfil(pico, "Pico Manhã", 'red', -0.175)
            peds_labels2 = plota_perfil(vale, "Vale", 'blue', 0.175)
            labels = peds_labels if peds_labels else peds_labels2
            if labels:
                plt.xticks(range(len(labels)), labels, rotation=90, fontsize=8)
            plt.title(f'Perfil de Carga a Bordo Simulado - {linha}')
            plt.xlabel('Pontos (Ordem na Viagem)')
            plt.ylabel('Passageiros a Bordo')
            plt.axhline(0, color='black', linewidth=1)
            plt.grid(True, linestyle='--', alpha=0.6)
            plt.legend()
            plt.tight_layout()
            plt.savefig(os.path.join(linha_out, f"perfil_carga_simulado.png"), dpi=150)
            plt.close()

if __name__ == '__main__':
    main()
