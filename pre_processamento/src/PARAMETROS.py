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

# Configuração da Janela Deslizante (Rolling Window) para Taxas Históricas
TAXA_PASSO_MINUTOS = 10   # Granularidade da saída (ex: 07:00, 07:10, 07:20)
TAXA_JANELA_MINUTOS = 60  # Tamanho da janela de busca centrada (ex: ±30 minutos)


# =============================================================================
# --- Parâmetros Físicos da Frota ---
# =============================================================================

# Padrões de veículo válidos conforme ABNT NBR 15570.
# O padrão "86" (BRT Misto) é explicitamente excluído (ver ADR de decisão).
PADROES_VALIDOS = ["MINIÔNIBUS", "CONVENCIONAL", "BRT PADRON", "BRT ARTICULADO"]
PADRAO_EXCLUIDO = "86"

# Densidade legal de passageiros em pé (passageiros/m²).
# Fonte: ANTP (Associação Nacional de Transportes Públicos) — Instrução de Proteção
# ao Usuário; e padrões da ABNT NBR 15570:2011 (Especificações técnicas para
# fabricação de veículos de características urbanas para o transporte coletivo
# de passageiros). Miniônibus: 4 pass/m²; demais padrões urbanos: 5 pass/m².
DENSIDADE_LEGAL_MINIBUS: int = 4   # pass/m²  — aplicável ao padrão MINIÔNIBUS
DENSIDADE_LEGAL_PADRAO:  int = 5   # pass/m²  — aplicável a CONVENCIONAL, BRT PADRON e BRT ARTICULADO

# Mapeamento padrão → densidade legal, consumido por gerar_parametros_frota.py
DENSIDADE_LEGAL_POR_PADRAO: dict = {
    "MINIÔNIBUS":      DENSIDADE_LEGAL_MINIBUS,
    "CONVENCIONAL":    DENSIDADE_LEGAL_PADRAO,
    "BRT PADRON":      DENSIDADE_LEGAL_PADRAO,
    "BRT ARTICULADO":  DENSIDADE_LEGAL_PADRAO,
}


# =============================================================================
# --- Parâmetros de Custo: Peças e Acessórios (CPA) ---
# =============================================================================

# Valores brutos extraídos diretamente da planilha do sistema global de custos.
# Fonte: data/01_raw/Custos/Custos médios convencional.xlsx
#        Aba "Custo variável" — seção "Peças e Acessórios" e "KM mensal"
#        Referência: média dos meses jan–jun/2025 (últimos 6 meses disponíveis).
CUSTO_MENSAL_PECAS_ACESSORIOS: float = 5_838_087.122  # R$/mês — Custo médio mensal de Peças e Acessórios (linha "Custo médio mensal", coluna B, seção Peças e Acessórios)
KM_MENSAL_SISTEMA:             float = 13_163_153.816  # km/mês — KM mensal total do sistema (linha "KM mensal", coluna B, aba Custo variável)

# Custo de Peças e Acessórios por quilômetro rodado — derivado das constantes acima.
# CPA_KM é o parâmetro que alimenta diretamente a função-objetivo de custo no NSGA-II.
CPA_KM: float = CUSTO_MENSAL_PECAS_ACESSORIOS / KM_MENSAL_SISTEMA  # R$/km


if __name__ == "__main__":
    # Teste rápido de leitura
    print(f"Arquivo PARAMETROS.py carregado com sucesso.")
    print(f"Caminhos globais: {list(CAMINHOS.__dict__.keys())}")


