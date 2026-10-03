import pandas as pd
import matplotlib.pyplot as plt
import os

def plot_taxas(linha, tipo_dia, rota, hora_inicio, hora_fim):
    filepath = f"data/02_intermed/linha_linha/taxas_desembarque/{linha}/{tipo_dia}.csv"
    if not os.path.exists(filepath):
        print(f"[ERRO] Arquivo não encontrado: {filepath}")
        return
        
    df = pd.read_csv(filepath, sep=';')
    
    # Converter a string HH:MM para hora inteira
    df['Hora'] = df['Faixa_Horaria'].str.split(':').str[0].astype(int)
    
    # Filtros
    mask = (df['Rota'] == rota) & (df['Hora'] >= hora_inicio) & (df['Hora'] <= hora_fim)
    df_filtrado = df[mask]
    
    if df_filtrado.empty:
        print(f"[AVISO] Nenhum dado encontrado para a rota {rota} entre {hora_inicio}h e {hora_fim}h.")
        return
        
    # Calcular Média e Máximo por Ponto
    agrupado = df_filtrado.groupby('Sequencia do PED')['Taxa_Desembarque'].agg(['mean', 'max']).reset_index()
    agrupado = agrupado.sort_values('Sequencia do PED')
    
    import numpy as np
    # Configuração do Gráfico
    plt.figure(figsize=(14, 7))
    x = np.arange(len(agrupado))
    width = 0.35
    plt.bar(x - width/2, agrupado['mean'], width, label='Taxa Média', color='#2ca02c')
    plt.bar(x + width/2, agrupado['max'], width, label='Taxa Máxima', color='#d62728')
    plt.xticks(x, agrupado['Sequencia do PED'])
    
    plt.title(f'Taxas de Desembarque - Linha {linha} | {rota}\nFaixa Horária: {hora_inicio}h às {hora_fim}h ({tipo_dia})', fontsize=14, pad=15)
    plt.xlabel('Sequência do Ponto (PED)', fontsize=12)
    plt.ylabel('Taxa Condicional de Desembarque', fontsize=12)
    plt.ylim(-0.05, 1.05)
    plt.xticks(agrupado['Sequencia do PED'], rotation=90, fontsize=8)
    
    # Destacar 100% de esvaziamento
    plt.axhline(y=1.0, color='gray', linestyle=':', alpha=0.7)
    
    plt.grid(True, axis='y', alpha=0.3)
    plt.legend(loc='upper left', fontsize=11)
    
    # Salvar sobrescrevendo sempre o mesmo arquivo
    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'output', 'taxa_desembarque')
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, 'desembarque_temp.png')
    out_path = os.path.abspath(out_path)
    
    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    plt.close()
    
    print(f"[OK] Gráfico gerado com sucesso em: {out_path}")

if __name__ == '__main__':
    # =========================================================================
    # PARÂMETROS DE EXECUÇÃO
    # Altere os valores abaixo para gerar diferentes visualizações
    # =========================================================================
    LINHA_ALVO = "3030_01"
    HORA_INICIAL = 6
    HORA_FINAL = 8
    SENTIDO = "Pc1->Pc2"
    TIPO_DO_DIA = "util"
    
    print(f"Gerando plot para {LINHA_ALVO} ({SENTIDO}) das {HORA_INICIAL}h às {HORA_FINAL}h...")
    plot_taxas(
        linha=LINHA_ALVO,
        tipo_dia=TIPO_DO_DIA,
        rota=SENTIDO,
        hora_inicio=HORA_INICIAL,
        hora_fim=HORA_FINAL
    )
