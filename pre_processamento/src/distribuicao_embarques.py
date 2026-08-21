""" Rateia embarques estimados da Prefeitura entre viagens reais do MCO.

Responsabilidade EXCLUSIVA: calcular quantos passageiros embarcam em cada PED
de cada viagem individual. NÃO simula desembarques nem carga — isso depende do
tipo de veículo, que é variável de decisão do NSGA-II.

Dependências:
  filtrar_mco.py
  extrair_estimativas.py

Entradas:
  data/02_intermed/mco_linhas/<linha>/<tipo_dia>.csv
  data/02_intermed/linha_linha/estimativas_linha/<linha>/<tipo_dia>.csv

Saídas:
  data/02_intermed/linha_linha/embarques_rateados/<linha>/<tipo_dia>.csv

Schema da Saída:
  [VIAGEM, SAIDA, SENTIDO, TOTAL_USUARIOS_MCO, Sequencia_PED, Embarques_Rateados]

Filtros/Premissas:
  - Foco exclusivo em Dias Úteis (ADR 0015)

Metodologia (ADRs relacionados):
  Para cada hora e sentido, o total de embarques estimado por PED (da Prefeitura)
  é distribuído entre as viagens do MCO proporcionalmente ao TOTAL USUARIOS de
  cada corrida (ADR 0016). O resultado é um embarque esperado por (viagem, PED)
  em escala de 1 dia típico.
"""

import os
import pandas as pd
import numpy as np
from PARAMETROS import LINHAS_ALVO, CAMINHOS

# --- Caminhos ---
DIR_MCO    = "data/02_intermed/mco_linhas"
DIR_EST    = "data/02_intermed/linha_linha/estimativas_linha"
DIR_OUTPUT = CAMINHOS.DIR_EMBARQUES_RATEADOS

TIPOS_DIA  = ["util"]   # ADR 0015: apenas dias úteis

MAPA_SENTIDO_ROTA = {
    "Ida":   "Pc1->Pc2",
    "Volta": "Pc2->Pc1",
}


# ---------------------------------------------------------------------------
# Leitura
# ---------------------------------------------------------------------------

def carregar_mco(linha_id: str, tipo_dia: str) -> pd.DataFrame:
    path = os.path.join(DIR_MCO, linha_id, f"{tipo_dia}.csv")
    if not os.path.exists(path):
        return pd.DataFrame()
    df = pd.read_csv(path, sep=";")
    df["SAIDA"] = pd.to_datetime(df["SAIDA"], errors="coerce")
    df = df.dropna(subset=["SAIDA"])
    df["TOTAL USUARIOS"] = pd.to_numeric(df["TOTAL USUARIOS"], errors="coerce").fillna(0)
    df = df[df["TOTAL USUARIOS"] > 0].copy()
    df["hora"] = df["SAIDA"].dt.hour
    return df.sort_values("SAIDA").reset_index(drop=True)


def carregar_estimativas(linha_id: str, tipo_dia: str) -> pd.DataFrame:
    path = os.path.join(DIR_EST, linha_id, f"{tipo_dia}.csv")
    if not os.path.exists(path):
        return pd.DataFrame()
    df = pd.read_csv(path, sep=";")
    df.columns = df.columns.str.strip()
    df["Rota"] = df["Rota"].str.strip()
    return df



# ---------------------------------------------------------------------------
# Pesos proporcionais por hora+sentido (MCO)
# ---------------------------------------------------------------------------

def calcular_pesos(df_mco: pd.DataFrame) -> pd.DataFrame:
    """
    Retorna df_mco com coluna 'peso' adicionada.
    peso_i = (TOTAL_USUARIOS_i / soma(TOTAL_USUARIOS)) * n_dias
    Isso normaliza a base MCO (que tem N dias) para a escala de 1 dia típico da Estimativa.
    """
    n_dias = df_mco["VIAGEM"].nunique()
    if n_dias == 0:
        n_dias = 1

    soma = (
        df_mco.groupby(["hora", "SENTIDO"])["TOTAL USUARIOS"]
        .transform("sum")
    )
    df_mco = df_mco.copy()
    df_mco["peso"] = np.where(soma > 0, (df_mco["TOTAL USUARIOS"] / soma) * n_dias, 0.0)
    return df_mco


# ---------------------------------------------------------------------------
# Rateio de embarques por viagem e PED
# ---------------------------------------------------------------------------

def ratear_embarques(viagem_row, df_est_rota) -> list:
    """
    Calcula embarques esperados por PED para UMA viagem.
    Retorna lista de dicts (um por PED).

    NÃO aplica taxa de desembarque nem simula carga — isso é responsabilidade
    do NSGA-II em runtime, pois depende do tipo de veículo alocado.
    """
    hora     = viagem_row["hora"]
    peso     = viagem_row["peso"]
    hora_col = str(hora)

    seqs = sorted(df_est_rota.index.tolist())
    registros = []

    for seq in seqs:
        if hora_col in df_est_rota.columns and seq in df_est_rota.index:
            embarques_rateados = float(df_est_rota.loc[seq, hora_col]) * peso
        else:
            embarques_rateados = 0.0

        registros.append({
            "VIAGEM":             str(viagem_row["VIAGEM"]),
            "SAIDA":              str(viagem_row["SAIDA"]),
            "SENTIDO":            viagem_row["SENTIDO"],
            "TOTAL_USUARIOS_MCO": viagem_row["TOTAL USUARIOS"],
            "Sequencia_PED":      int(seq),
            "Embarques_Rateados": round(embarques_rateados, 4),
        })

    return registros


# ---------------------------------------------------------------------------
# Orquestrador por linha/tipo_dia
# ---------------------------------------------------------------------------

def processar(linha_id: str, tipo_dia: str):
    df_mco = carregar_mco(linha_id, tipo_dia)
    df_est = carregar_estimativas(linha_id, tipo_dia)

    if df_mco.empty:
        print(f"  [{tipo_dia}] MCO vazio. Pulando.")
        return
    if df_est.empty:
        print(f"  [{tipo_dia}] Estimativas vazias. Pulando.")
        return

    print(f"  [{tipo_dia}] MCO: {len(df_mco)} viagens")

    df_mco = calcular_pesos(df_mco)

    resultados = []

    for _, viagem_row in df_mco.iterrows():
        sentido = viagem_row["SENTIDO"]
        rota    = MAPA_SENTIDO_ROTA.get(sentido)
        if rota is None:
            continue

        df_est_rota = df_est[df_est["Rota"] == rota].set_index("Seq")
        if df_est_rota.empty:
            continue

        resultados.extend(ratear_embarques(viagem_row, df_est_rota))

    if not resultados:
        print(f"  [{tipo_dia}] Sem resultados.")
        return

    df_res = pd.DataFrame(resultados)
    out_dir = os.path.join(DIR_OUTPUT, linha_id)
    os.makedirs(out_dir, exist_ok=True)
    out_file = os.path.join(out_dir, f"{tipo_dia}.csv")
    df_res.to_csv(out_file, sep=";", index=False, encoding="utf-8-sig")

    total_emb = df_res["Embarques_Rateados"].sum()
    print(f"  [{tipo_dia}] Salvo: {out_file} | {len(df_res):,} registros | Embarques totais: {total_emb:.1f}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print("=== distribuicao_embarques.py (ADR 0016 - Rateio Proporcional MCO) ===")
    print(f"Linhas-alvo: {LINHAS_ALVO}\n")

    for linha_id in LINHAS_ALVO:
        print(f"\n[{linha_id}]")
        for tipo_dia in TIPOS_DIA:
            processar(linha_id, tipo_dia)

    print("\n=== Finalizado ===")


if __name__ == "__main__":
    main()
