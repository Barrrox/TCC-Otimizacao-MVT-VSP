import json
import os

# Caminhos dos arquivos
base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
path_frota = os.path.join(base_dir, "data", "02_intermed", "geral", "parametros_frota.json")
path_cvkm = os.path.join(base_dir, "data", "02_intermed", "geral", "cvkm_por_tipo.json")

# Mapeamento dos nomes de frota para os nomes de CV_km
tipos = [ "MINIÔNIBUS", "CONVENCIONAL","BRT PADRON", "BRT ARTICULADO"]

# Carregar dados
with open(path_frota, 'r', encoding='utf-8') as f:
    frota = json.load(f)

with open(path_cvkm, 'r', encoding='utf-8') as f:
    cvkm = json.load(f)

# Calcular e imprimir
print(f"{'Tipo':<15} | {'Área Útil (m²)':<15} | {'Assentos (Média)':<18} | {'Cap. Média Total':<18} | {'CV_km':<8} | {'Eficiência':<12}")
print("-" * 95)

for tipo in tipos:
    area_util = frota[tipo]["area_util_media"]
    capacidade = frota[tipo]["capacidade_media"]
    assentos = frota[tipo]["media_assentos"]
    custo = cvkm[tipo]["CV_km"]
    ratio = capacidade / custo
    
    print(f"{tipo:<15} | {area_util:<15.2f} | {assentos:<18.1f} | {capacidade:<18.1f} | {custo:<8.4f} | {ratio:<12.4f}")
