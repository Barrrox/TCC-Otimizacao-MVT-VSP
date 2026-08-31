import json
import os

# Caminhos dos arquivos
base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
path_frota = os.path.join(base_dir, "data", "02_intermed", "geral", "parametros_frota.json")
path_cvkm = os.path.join(base_dir, "data", "02_intermed", "geral", "cvkm_por_tipo.json")

# Mapeamento dos nomes de frota para os nomes de CV_km
map_nomes = {
    "MINIÔNIBUS": "mini",
    "CONVENCIONAL": "basico",
    "BRT PADRON": "padron",
    "BRT ARTICULADO": "articulado"
}

# Carregar dados
with open(path_frota, 'r', encoding='utf-8') as f:
    frota = json.load(f)

with open(path_cvkm, 'r', encoding='utf-8') as f:
    cvkm = json.load(f)

# Calcular e imprimir
print(f"{'Tipo':<12} | {'Área Útil (m²)':<15} | {'Assentos (Média)':<18} | {'Cap. Média Total':<18} | {'CV_km':<8} | {'Eficiência':<12}")
print("-" * 95)

for nome_frota, nome_cvkm in map_nomes.items():
    area_util = frota[nome_frota]["area_util_media"]
    capacidade = frota[nome_frota]["media_capacidade"]
    assentos = frota[nome_frota]["media_assentos"]
    custo = cvkm[nome_cvkm]["CV_km"]
    ratio = capacidade / custo
    
    print(f"{nome_cvkm:<12} | {area_util:<15.2f} | {assentos:<18.1f} | {capacidade:<18.1f} | {custo:<8.4f} | {ratio:<12.4f}")
