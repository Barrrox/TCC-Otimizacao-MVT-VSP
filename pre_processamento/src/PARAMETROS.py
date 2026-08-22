from dataclasses import dataclass
from typing import Dict, Optional

# --- Caminhos Globais ---
LINHAS_ALVO = ['4802A_05', '638_01', '3030_01', '8350_02']

@dataclass
class CaminhosGlobais:
    """Caminhos padronizados para arquivos de entrada e saída."""
    # Itinerário
    INPUT_ITINERARIO: str = "data/01_raw/Itinerario/20260504_itinerario_transp_coletivo.csv"
    
    # Sobe e Desce / Estimativas
    INPUT_SOBE_DESCE_BRUTO: str = "data/01_raw/Sobe e desce/20260506_Sobe_e_Desce.csv"
    DIR_ESTIMATIVAS: str = "data/01_raw/EmbarquesDesmbarques/Estimativas"
    
    # Matriz Operacional (MCO)
    FILE_MCO: str = "data/01_raw/MatrizConsolidadaOperacional/CONVENCIONAL/mco-09-2025.csv"
    
    # Processados Intermediários
    DIR_PEDS_LINHA: str = "data/02_intermed/geral/sobe_desce_linha"
    DIR_DISTANCIAS_PONTOS: str = "data/02_intermed/linha_linha/distancias_pontos"
    DIR_TEMPOS_PONTOS: str = "data/02_intermed/linha_linha/tempos_por_ponto"
    DIR_HEADWAYS: str = "data/02_intermed/linha_linha/headways"
    DIR_EMBARQUES_RATEADOS: str = "data/02_intermed/linha_linha/embarques_rateados"
    FILE_MEGA_PLANILHA: str = "data/02_intermed/geral/megadados_linhas.csv"
    
CAMINHOS = CaminhosGlobais()


if __name__ == "__main__":
    # Teste rápido de leitura
    print(f"Arquivo PARAMETROS.py carregado com sucesso.")
    print(f"Caminhos globais: {list(CAMINHOS.__dict__.keys())}")


