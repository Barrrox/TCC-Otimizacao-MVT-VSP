""" Calcula as distâncias reais entre os pontos (Map Matching) e corrige sequências.

Dependências:
  Nenhuma script antecedente (pode rodar de forma independente após download do geojson).

Entradas:
  CAMINHOS.INPUT_ITINERARIO (Geometria WKT das rotas reais)
  CAMINHOS.DIR_PEDS_LINHA/<linha>.csv (Coordenadas lat/lon dos PEDs)

Saídas:
  data/02_intermed/linha_linha/distancias_pontos/<linha>.csv (Grafo de distâncias PED a PED)
  data/02_intermed/linha_linha/distancias_pontos/mapa_peds_<linha>.csv (Dicionário De/Para)

Schema da Saída (Mapa):
  [Rota, PED_Original, PED_Final]

Filtros/Premissas:
  - Baseia-se no sistema de coordenadas UTM (EPSG:31983) para conversão métrica real
  - Pontos com mesma coordenada exata ou mesma projeção espacial na geometria são unidos

Metodologia (ADRs relacionados):
  Projeta as coordenadas GPS dos pontos oficiais sobre a curva paramétrica (LineString) real da rota dos ônibus. Este processo (Map Matching espacial) garante duas coisas vitais: 1) calcula a distância exata em metros que o ônibus percorre entre um ponto e outro, 2) corrige a sequência oficial da Prefeitura que muitas vezes vem embaralhada na base tabular (ADR 0006). Quando dois pontos caem no exato mesmo metro ao longo do fio da rota, o código os funde gerando um "mapa_peds" (ADR 0007 / ADR 0008) para conservação de embarques nas etapas seguintes.
"""

import os
import pandas as pd
import shapely.wkt
from shapely.geometry import Point
from pyproj import Transformer
from PARAMETROS import CAMINHOS, LINHAS_ALVO

INPUT_ITINERARIO = CAMINHOS.INPUT_ITINERARIO
INPUT_PEDS_DIR = CAMINHOS.DIR_PEDS_LINHA
OUTPUT_DIR = CAMINHOS.DIR_DISTANCIAS_PONTOS

transformer = Transformer.from_crs("epsg:4326", "epsg:31983", always_xy=True)

def calcular_distancias():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    print("Lendo itinerários...")
    df_itin = pd.read_csv(INPUT_ITINERARIO, sep=';')
    df_itin.columns = df_itin.columns.str.strip()
    df_itin['CODIGO_LINHA'] = df_itin['CODIGO_LINHA'].astype(str).str.strip()
    col_pc = [c for c in df_itin.columns if 'NUMERO_PC' in c][0]
    
    for linha_id in LINHAS_ALVO:
        print(f"\nProcessando {linha_id}...")
        cod_linha, sublinha_str = linha_id.split('_')
        num_sublinha = int(sublinha_str)
        
        itin_linha = df_itin[(df_itin['CODIGO_LINHA'] == cod_linha) & (df_itin['NUMERO_SUBLINHA'] == num_sublinha)]
        if itin_linha.empty:
            print(f"[AVISO] Itinerário ausente para {linha_id}")
            continue
            
        linhas_geom = {}
        for _, row in itin_linha.iterrows():
            sentido = 'Pc1->Pc2' if int(row[col_pc]) == 1 else 'Pc2->Pc1'
            linhas_geom[sentido] = shapely.wkt.loads(row['GEOMETRIA'])
            
        arquivo_peds = os.path.join(INPUT_PEDS_DIR, f"{linha_id}.csv")
        if not os.path.exists(arquivo_peds):
            continue
            
        df_peds = pd.read_csv(arquivo_peds, sep=';')
        df_peds.columns = df_peds.columns.str.strip()
        df_peds['Dia Semana'] = df_peds['Dia Semana'].astype(str).str.strip().str.lower()
        
        # [Correção]: Filtrar apenas dias úteis para evitar mistura de itinerários de datas diferentes (fim de semana)
        dias_uteis = {'segunda', 'terca', 'terça', 'quarta', 'quinta', 'sexta', 'util', 'útil'}
        df_peds = df_peds[df_peds['Dia Semana'].isin(dias_uteis)]
        
        df_peds['Sequencia do PED'] = pd.to_numeric(df_peds['Sequencia do PED'], errors='coerce')
        df_peds = df_peds.dropna(subset=['Sequencia do PED', 'Latitude', 'Longitude'])
        
        peds_unicos = df_peds.groupby(['Rota', 'Sequencia do PED']).first().reset_index()
        peds_unicos['Rota'] = peds_unicos['Rota'].str.strip()
        
        # Mapeamento Base: PED_Original -> PED_Final
        df_mapa_linha = peds_unicos[['Rota', 'Sequencia do PED']].copy()
        df_mapa_linha.columns = ['Rota', 'PED_Original']
        df_mapa_linha['PED_Final'] = df_mapa_linha['PED_Original']
        
        # CASO 1: Resolver Coordenadas Idênticas
        peds_unicos['PED_Agrupado_Coord'] = peds_unicos.groupby(['Rota', 'Latitude', 'Longitude'])['Sequencia do PED'].transform('first')
        mapa_c1 = dict(zip(zip(peds_unicos['Rota'], peds_unicos['Sequencia do PED']), peds_unicos['PED_Agrupado_Coord']))
        df_mapa_linha['PED_Final'] = df_mapa_linha.apply(lambda r: mapa_c1.get((r['Rota'], r['PED_Final']), r['PED_Final']), axis=1)
        
        # Agora dropamos os duplicados de coordenada na lista de pontos únicos para projetar
        peds_unicos = peds_unicos.drop_duplicates(subset=['Rota', 'Latitude', 'Longitude'], keep='first')
        
        resultados = []
        mapas_c2_list = []
        
        for rota, geom_linha in linhas_geom.items():
            df_rota = peds_unicos[peds_unicos['Rota'] == rota].sort_values('Sequencia do PED')
            if df_rota.empty:
                continue
                
            projecoes = []
            ultima_proj = 0.0
            
            for _, row in df_rota.iterrows():
                lon_str = str(row['Longitude']).replace(',', '.')
                lat_str = str(row['Latitude']).replace(',', '.')
                try:
                    lon, lat = float(lon_str), float(lat_str)
                except:
                    continue
                
                x, y = transformer.transform(lon, lat)
                ponto_utm = Point(x, y)
                
                if ultima_proj == 0.0:
                    try:
                        from shapely.ops import substring
                        head_geom = substring(geom_linha, 0, geom_linha.length * 0.3)
                        proj_global = head_geom.project(ponto_utm)
                    except Exception:
                        proj_global = geom_linha.project(ponto_utm)
                else:
                    try:
                        from shapely.ops import substring
                        inicio_jan = max(0.0, ultima_proj - 2000.0)
                        fim_jan = min(ultima_proj + 3000.0, geom_linha.length)
                        segmento = substring(geom_linha, inicio_jan, fim_jan)
                        
                        proj_local = segmento.project(ponto_utm)
                        proj_global = inicio_jan + proj_local
                    except Exception:
                        proj_global = geom_linha.project(ponto_utm)
                
                ultima_proj = proj_global
                
                projecoes.append({
                    'Sequencia_PED': row['Sequencia do PED'],
                    'Endereco': row['Endereco do PED'],
                    'Distancia_Acumulada': proj_global
                })
                
            if not projecoes:
                continue
                
            df_proj = pd.DataFrame(projecoes)
            df_proj['Rota'] = rota
            
            # ORDENAÇÃO ESPACIAL
            df_proj = df_proj.sort_values('Distancia_Acumulada')
            
            # CASO 2: Remover projeções colidentes
            df_proj['PED_Agrupado_Proj'] = df_proj.groupby('Distancia_Acumulada')['Sequencia_PED'].transform('first')
            mapas_c2_list.append(df_proj[['Rota', 'Sequencia_PED', 'PED_Agrupado_Proj']])
            
            df_proj = df_proj.drop_duplicates(subset=['Distancia_Acumulada'], keep='first')
            
            # Calcula o delta
            df_proj['Distancia_Trecho_m'] = df_proj['Distancia_Acumulada'].diff().fillna(0).round(2)
            
            # Reconstrói os caminhos
            df_proj['PED_Origem'] = df_proj['Sequencia_PED'].shift(1)
            df_proj['PED_Destino'] = df_proj['Sequencia_PED']
            df_proj['Endereco_Origem'] = df_proj['Endereco'].shift(1)
            df_proj['Endereco_Destino'] = df_proj['Endereco']
            
            df_proj = df_proj.dropna(subset=['PED_Origem'])
            
            cols = ['Rota', 'PED_Origem', 'PED_Destino', 'Endereco_Origem', 'Endereco_Destino', 'Distancia_Trecho_m']
            resultados.append(df_proj[cols])
            
        # Salva mapa do Caso 2
        if mapas_c2_list:
            df_mapa_c2 = pd.concat(mapas_c2_list, ignore_index=True)
            mapa_c2_dict = dict(zip(zip(df_mapa_c2['Rota'], df_mapa_c2['Sequencia_PED']), df_mapa_c2['PED_Agrupado_Proj']))
            df_mapa_linha['PED_Final'] = df_mapa_linha.apply(lambda r: mapa_c2_dict.get((r['Rota'], r['PED_Final']), r['PED_Final']), axis=1)
            
        out_mapa_file = os.path.join(OUTPUT_DIR, f"mapa_peds_{linha_id}.csv")
        df_mapa_linha.to_csv(out_mapa_file, sep=';', index=False, encoding='utf-8-sig')
            
        if resultados:
            df_final = pd.concat(resultados, ignore_index=True)
            df_final['PED_Origem'] = df_final['PED_Origem'].astype(int)
            df_final['PED_Destino'] = df_final['PED_Destino'].astype(int)
            
            out_file = os.path.join(OUTPUT_DIR, f"{linha_id}.csv")
            df_final.to_csv(out_file, sep=';', index=False, encoding='utf-8-sig')
            print(f"  [{linha_id}] Salvo {len(df_final)} trechos (Ordenação Física) -> {out_file}")
            print(f"  [{linha_id}] Mapeamento de PEDs salvo -> {out_mapa_file}")

    print("\nProcesso finalizado!")

if __name__ == '__main__':
    calcular_distancias()