import pandas as pd
import os
from PARAMETROS import CAMINHOS, LINHAS_ALVO

DIR_ESTIMATIVAS_LINHA = 'data/02_intermed/linha_linha/estimativas_linha'
DIR_TAXAS = 'data/02_intermed/linha_linha/taxas_desembarque'
OUTPUT_DIR = 'data/02_intermed/linha_linha/carga_ponto_a_ponto'

def processar_distribuicao():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    for linha in LINHAS_ALVO:
        print(f"\nDistribuindo carga da linha {linha}...")
        
        out_linha = os.path.join(OUTPUT_DIR, linha)
        os.makedirs(out_linha, exist_ok=True)
        
        for tipo_dia in ['util', 'sabado', 'domingo']:
            arq_est = os.path.join(DIR_ESTIMATIVAS_LINHA, linha, f"{tipo_dia}.csv")
            arq_tax = os.path.join(DIR_TAXAS, linha, f"{tipo_dia}.csv")
            
            if not (os.path.exists(arq_est) and os.path.exists(arq_tax)):
                print(f"  [{tipo_dia}] Arquivos ausentes (Estimativa ou Taxa).")
                continue
                
            df_est = pd.read_csv(arq_est, sep=';')
            df_tax = pd.read_csv(arq_tax, sep=';')
            
            # Preparar Taxas por Hora Fechada
            df_tax['Hora'] = df_tax['Hora Viagem'].astype(str).str.split(':').str[0].astype(int)
            
            # Média da taxa por hora
            taxa_hora = df_tax.groupby(['Rota', 'Sequencia do PED', 'Hora'])['Taxa_Desembarque'].mean().reset_index()
            # Fallback: média do dia inteiro para o PED
            taxa_dia = df_tax.groupby(['Rota', 'Sequencia do PED'])['Taxa_Desembarque'].mean().reset_index()
            
            resultados = []
            
            # Garantir ordem lógica (Ida -> Volta)
            rotas_existentes = list(df_est['Rota'].unique())
            rotas_ordem = [r for r in ['Pc1->Pc2', 'Pc2->Pc1'] if r in rotas_existentes]
            if not rotas_ordem:
                rotas_ordem = rotas_existentes
                
            carga_atual = 0.0  # Estado contínuo para o dia todo (Encadeamento das viagens)
            
            for hora in range(24):
                hora_str = str(hora)
                if hora_str not in df_est.columns:
                    continue
                    
                for rota in rotas_ordem:
                    df_est_rota = df_est[df_est['Rota'] == rota].sort_values('Seq')
                    
                    taxa_h_rota = taxa_hora[taxa_hora['Rota'] == rota]
                    taxa_d_rota = taxa_dia[taxa_dia['Rota'] == rota]
                    
                    for _, row in df_est_rota.iterrows():
                        seq = row['Seq']
                        embarques = float(row[hora_str])
                        
                        carga_atual += embarques
                        
                        # Buscar taxa de desembarque
                        t = taxa_h_rota[(taxa_h_rota['Sequencia do PED'] == seq) & (taxa_h_rota['Hora'] == hora)]
                        if not t.empty:
                            taxa = t['Taxa_Desembarque'].iloc[0]
                        else:
                            t_d = taxa_d_rota[taxa_d_rota['Sequencia do PED'] == seq]
                            if not t_d.empty:
                                taxa = t_d['Taxa_Desembarque'].iloc[0]
                            else:
                                taxa = 0.0
                                
                        desembarques = carga_atual * taxa
                        carga_atual -= desembarques
                        
                        if carga_atual < 0:
                            carga_atual = 0.0
                        
                        resultados.append({
                            'Rota': rota,
                            'Hora': hora,
                            'Sequencia_PED': int(seq),
                            'Embarques': round(embarques, 2),
                            'Desembarques': round(desembarques, 2),
                            'Carga_Veiculo': round(carga_atual, 2)
                        })
                        
            if resultados:
                df_res = pd.DataFrame(resultados)
                out_file = os.path.join(out_linha, f"{tipo_dia}.csv")
                df_res.to_csv(out_file, sep=';', index=False, encoding='utf-8-sig')
                print(f"  [{tipo_dia}] Carga simulada salva ({len(df_res)} registros).")
            else:
                print(f"  [{tipo_dia}] Sem dados numéricos para simular.")

    print("\nProcesso finalizado!")

if __name__ == '__main__':
    processar_distribuicao()
