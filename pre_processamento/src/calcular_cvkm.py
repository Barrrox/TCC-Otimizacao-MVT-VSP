"""
calcular_cvkm.py
----------------
Calcula o Custo Variável por quilômetro (CV_km) para cada tipo de veículo
do TCC (mini, basico, padron, articulado).

Fórmula:
    CV_km(tipo) = CMB + CLB + CAR + CRD + CPA_km + CAB

    CMB     — Combustível (R$/km)
    CLB     — Lubrificantes = CMB × COEF_LUBRIFICANTE
    CAR     — ARLA 32 (R$/km)
    CRD     — Rodagem/pneus (R$/km)
    CPA_km  — Peças e acessórios (R$/km), convertido de R$/mês via km/veíc/mês
    CAB     — Custo ambiental (R$/km), constante global rateada na produção do sistema

Fontes: IT SUMOB 005/2025, IT SUMOB 012/2023, Manual ANTP 2017, Relatório Final SUMOB.
Saída:  data/02_intermed/geral/cvkm_por_tipo.json
"""

import json
import os
import sys

# Garante que o script encontra PARAMETROS.py ao ser executado diretamente
sys.path.insert(0, os.path.dirname(__file__))

from PARAMETROS import (
    CAB_ANUAL_TOTAL,
    CPA_MENSAL,
    COEF_ARLA,
    COEF_LUBRIFICANTE,
    CONSUMO_DIESEL_L_KM,
    KM_VEICULO_MES,
    PNEU_N,
    PNEU_PRECO,
    PNEU_VDU,
    PRECO_ARLA_L,
    PRECO_DIESEL_CONV,
    PRECO_DIESEL_SUPLE,
    PROD_KM_ANUAL_CONV,
    RECAP_N,
    RECAP_PRECO,
)

# ---------------------------------------------------------------------------
# Constantes derivadas (calculadas uma vez, não hardcoded)
# ---------------------------------------------------------------------------

# CAB é constante para todos os tipos (rateio por produção km do sistema)
CAB: float = CAB_ANUAL_TOTAL / PROD_KM_ANUAL_CONV  # R$/km

# Mini pertence ao Sistema Suplementar — preço de diesel diferente
PRECO_DIESEL_POR_TIPO: dict[str, float] = {
    "mini":       PRECO_DIESEL_SUPLE,
    "basico":     PRECO_DIESEL_CONV,
    "padron":     PRECO_DIESEL_CONV,
    "articulado": PRECO_DIESEL_CONV,
}

TIPOS = ["mini", "basico", "padron", "articulado"]

# Mapeamento nome interno → nome ABNT (NBR 15570).
# Garante que cvkm_por_tipo.json use a mesma nomenclatura do avaliador NSGA-II
# e de parametros_frota.json. ADR: decisão registrada em ADR 0020.
NOME_ABNT: dict[str, str] = {
    "mini":       "MINI\u00d4NIBUS",      # MINIÔNIBUS
    "basico":     "CONVENCIONAL",
    "padron":     "BRT PADRON",
    "articulado": "BRT ARTICULADO",
}


# ---------------------------------------------------------------------------
# Funções de cálculo por componente
# ---------------------------------------------------------------------------

def calcular_cmb(tipo: str) -> float:
    """Combustível (R$/km): consumo × preço diesel."""
    return CONSUMO_DIESEL_L_KM[tipo] * PRECO_DIESEL_POR_TIPO[tipo]


def calcular_clb(cmb: float) -> float:
    """Lubrificantes (R$/km): 2,9% do custo de combustível — Manual ANTP 2017."""
    return cmb * COEF_LUBRIFICANTE


def calcular_car(tipo: str) -> float:
    """ARLA 32 (R$/km): 5% do volume de diesel × preço ARLA — ANTP 2017."""
    return CONSUMO_DIESEL_L_KM[tipo] * COEF_ARLA * PRECO_ARLA_L


def calcular_crd(tipo: str) -> float:
    """Rodagem/pneus (R$/km): ((preco_pneu + n_recap × preco_recap) × n_pneus) / VDU."""
    custo_pneu_total = (PNEU_PRECO[tipo] + RECAP_N[tipo] * RECAP_PRECO[tipo]) * PNEU_N[tipo]
    return custo_pneu_total / PNEU_VDU[tipo]


def calcular_cpa_km(tipo: str) -> float:
    """Peças e acessórios (R$/km): CPA_mensal / km_veíc_mês — Opção B2, IT SUMOB 005/2025."""
    return CPA_MENSAL[tipo] / KM_VEICULO_MES[tipo]


# ---------------------------------------------------------------------------
# Cálculo principal
# ---------------------------------------------------------------------------

def calcular_cvkm_todos() -> dict:
    """
    Retorna dict com componentes e CV_km total por tipo.

    Chaves do dicionário de saída são os nomes ABNT (NBR 15570), alinhados com
    parametros_frota.json e com o avaliador NSGA-II. O nome interno é preservado
    no campo 'tipo_interno' para rastreabilidade.
    """
    resultado = {}
    for tipo in TIPOS:
        cmb    = calcular_cmb(tipo)
        clb    = calcular_clb(cmb)
        car    = calcular_car(tipo)
        crd    = calcular_crd(tipo)
        cpa_km = calcular_cpa_km(tipo)
        cab    = CAB
        cv_km  = cmb + clb + car + crd + cpa_km + cab

        nome = NOME_ABNT[tipo]  # chave canônica ABNT
        resultado[nome] = {
            "tipo_interno": tipo,          # rastreabilidade: mini/basico/padron/articulado
            "CMB":    round(cmb,    6),
            "CLB":    round(clb,    6),
            "CAR":    round(car,    6),
            "CRD":    round(crd,    6),
            "CPA_km": round(cpa_km, 6),
            "CAB":    round(cab,    6),
            "CV_km":  round(cv_km,  6),
        }
    return resultado


# ---------------------------------------------------------------------------
# Exibição — tabela de conferência no terminal
# ---------------------------------------------------------------------------

def imprimir_tabela(dados: dict) -> None:
    componentes = ["CMB", "CLB", "CAR", "CRD", "CPA_km", "CAB", "CV_km"]
    nomes_abnt = list(dados.keys())   # MINIÔNIBUS, CONVENCIONAL, BRT PADRON, BRT ARTICULADO
    col_w = 14

    # Cabeçalho (nomes ABNT abreviados para caber na tabela)
    header = f"{'Componente':<10}" + "".join(f"{n:>{col_w}}" for n in nomes_abnt)
    separador = "-" * len(header)
    print("\n=== CV_km por Tipo de Veículo (R$/km) ===")
    print(separador)
    print(header)
    print(separador)

    for comp in componentes:
        if comp == "CV_km":
            print(separador)
        linha = f"{comp:<10}"
        for nome in nomes_abnt:
            val = dados[nome][comp]
            linha += f"{val:>{col_w}.4f}"
        print(linha)

    print(separador)
    print(f"\nCAB global = R$ {CAB:.6f}/km  (R$ {CAB_ANUAL_TOTAL:,.2f} / {PROD_KM_ANUAL_CONV:,.2f} km/ano)")
    print(f"Chaves ABNT: {nomes_abnt}")
    print()


# ---------------------------------------------------------------------------
# Persistência
# ---------------------------------------------------------------------------

def salvar_json(dados: dict, caminho: str) -> None:
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
    print(f"Salvo em: {caminho}")


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Caminho relativo ao diretório de execução (pre_processamento/)
    OUTPUT_PATH = os.path.join(
        os.path.dirname(__file__), "..", "data", "02_intermed", "geral", "cvkm_por_tipo.json"
    )
    OUTPUT_PATH = os.path.normpath(OUTPUT_PATH)

    dados = calcular_cvkm_todos()
    imprimir_tabela(dados)
    salvar_json(dados, OUTPUT_PATH)
