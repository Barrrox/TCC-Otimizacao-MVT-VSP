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

# Mapeamento padrão -> densidade legal, consumido por gerar_parametros_frota.py
DENSIDADE_LEGAL_POR_PADRAO: dict = {
    "MINIÔNIBUS":      DENSIDADE_LEGAL_MINIBUS,
    "CONVENCIONAL":    DENSIDADE_LEGAL_PADRAO,
    "BRT PADRON":      DENSIDADE_LEGAL_PADRAO,
    "BRT ARTICULADO":  DENSIDADE_LEGAL_PADRAO,
}


# =============================================================================
# --- Parâmetros de Custo: Peças e Acessórios (CPA) — Abordagem anterior ---
# =============================================================================

# Abordagem anterior: CPA único para o sistema inteiro (sem distinção por tipo de veículo).
# Substituída pela abordagem por tipo (ver bloco MANUTENÇÃO abaixo).
# Fonte: data/01_raw/Custos/Custos médios convencional.xlsx
#        Aba "Custo variável" — seção "Peças e Acessórios" e "KM mensal"
#        Referência: média dos meses jan–jun/2025 (últimos 6 meses disponíveis).
# CUSTO_MENSAL_PECAS_ACESSORIOS: float = 5_838_087.122  # R$/mês — sistema inteiro
# KM_MENSAL_SISTEMA:             float = 13_163_153.816  # km/mês — sistema inteiro
# CPA_KM: float = CUSTO_MENSAL_PECAS_ACESSORIOS / KM_MENSAL_SISTEMA  # R$/km — sistema inteiro


# =============================================================================
# --- Parâmetros de Custo Variável por km (CV_km) ---
# Tipos de veículo: 'mini', 'basico', 'padron', 'articulado' (sem midiônibus)
# =============================================================================

# === COMBUSTÍVEL ===
# Preço do diesel por sistema operacional — IT SUMOB 005/2025 (projeção 2026)
PRECO_DIESEL_CONV  = 4.614   # R$/L — Sistema Convencional
PRECO_DIESEL_SUPLE = 5.750   # R$/L — Sistema Suplementar (mini)

# Consumo médio de diesel por tipo de veículo — Relatório Final SUMOB
CONSUMO_DIESEL_L_KM = {
    "mini":       0.300,   # L/km
    "basico":     0.495,   # L/km
    "padron":     0.602,   # L/km
    "articulado": 0.870,   # L/km
}

# === LUBRIFICANTES ===
# Coeficiente percentual sobre o preço do diesel — Manual ANTP 2017
COEF_LUBRIFICANTE = 0.029   # fração do preço do diesel por litro consumido

# === ARLA 32 ===
# Aditivo de arrefecimento de NOx (obrigatório em motores Euro V+) — ANTP 2017 / IT SUMOB 005/2025
COEF_ARLA    = 0.05    # fração do volume de diesel consumido (L ARLA / L diesel)
PRECO_ARLA_L = 2.16    # R$/L — IT SUMOB 005/2025

# === RODAGEM (Pneus) ===
# Fórmula: CRD(tipo) = ((PNEU_PRECO + RECAP_N * RECAP_PRECO) * PNEU_N) / PNEU_VDU
# Fonte: IT SUMOB 005/2025 e IT SUMOB 012/2023 / ANTP 2017

PNEU_PRECO = {           # R$/unidade — preço pneu novo
    "mini":        786.07,
    "basico":     2508.87,
    "padron":     2801.04,
    "articulado": 2801.04,
}

RECAP_PRECO = {          # R$/unidade — preço de recapagem (mini não usa recapagem)
    "mini":         0.00,
    "basico":     647.45,
    "padron":     642.50,
    "articulado": 642.50,
}

RECAP_N = {              # número de recapagens por vida útil do pneu
    "mini":       0,
    "basico":     3,
    "padron":     3,
    "articulado": 3,
}

PNEU_N = {               # número de pneus por veículo
    "mini":        6,
    "basico":      6,
    "padron":      6,
    "articulado": 10,
}

PNEU_VDU = {             # vida útil do pneu (km)
    "mini":        50_000,
    "basico":     125_000,
    "padron":     125_000,
    "articulado": 125_000,
}

# === MANUTENÇÃO — Peças e Acessórios (CPA) ===
# Custo mensal por veículo por tipo — IT SUMOB 012/2023
CPA_MENSAL = {
    "mini":        1_231.54,  # R$/mês/veículo — Sistema Suplementar
    "basico":      1_648.19,  # R$/mês/veículo — Sistema Convencional (Ônibus Básico)
    "padron":      2_188.79,  # R$/mês/veículo — Sistema Convencional (BRT Padron)
    "articulado":  2_188.79,  # R$/mês/veículo — Sistema Convencional (BRT Articulado)
}

# Quilometragem mensal média por veículo — Opção B2, IT SUMOB 005/2025 (projeção 2026)
# Mini usa frota/km do Sistema Suplementar; demais usam Sistema Convencional.
KM_VEICULO_MES_SUPLE = 4_483.73   # km/veículo/mês — Sistema Suplementar (mini)
KM_VEICULO_MES_CONV  = 4_871.63   # km/veículo/mês — Sistema Convencional (basico, padron, articulado)

# Mapeamento tipo -> km/veíc/mês (usado por calcular_cvkm.py)
KM_VEICULO_MES = {
    "mini":        KM_VEICULO_MES_SUPLE,
    "basico":      KM_VEICULO_MES_CONV,
    "padron":      KM_VEICULO_MES_CONV,
    "articulado":  KM_VEICULO_MES_CONV,
}

# === CUSTO AMBIENTAL (CAB) ===
# Rateado sobre a produção km anual do sistema convencional — IT SUMOB 005/2025
CAB_ANUAL_TOTAL    = 4_303_891.80    # R$/ano — custo ambiental total do sistema convencional
PROD_KM_ANUAL_CONV = 157_957_845.84  # km/ano — produção anual do sistema convencional


if __name__ == "__main__":
    # Teste rápido de leitura
    print(f"Arquivo PARAMETROS.py carregado com sucesso.")
    print(f"Caminhos globais: {list(CAMINHOS.__dict__.keys())}")
    print(f"Tipos de veículo: {list(CONSUMO_DIESEL_L_KM.keys())}")
