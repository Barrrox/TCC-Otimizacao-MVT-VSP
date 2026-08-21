""" Calcula a lotação (passageiros) ponto-a-ponto para cada viagem real do MCO.

Dependências:
  filtrar_mco.py
  extrair_estimativas.py
  taxas_desembarque.py

Entradas:
  data/02_intermed/mco_linhas/<linha>/<tipo_dia>.csv
  data/02_intermed/linha_linha/estimativas_linha/<linha>/<tipo_dia>.csv
  data/02_intermed/linha_linha/taxas_desembarque/<linha>/<tipo_dia>.csv

Saídas:
  data/03_processed/<linha>/<tipo_dia>_viagens.csv

Schema da Saída:
  [VIAGEM, SAIDA, SENTIDO, VEICULO, TOTAL_USUARIOS_MCO, Sequencia_PED, Embarques, Desembarques, Carga_Veiculo]

Filtros/Premissas:
  - Foco exclusivo em Dias Úteis (ADR 0015)
  - Viagens individuais simuladas em isolamento absoluto (ADR 0014)
  - Carga do ônibus é resetada para 0 ao início de toda viagem

Metodologia (ADRs relacionados):
  O código faz o rateio da demanda consolidada para as viagens individuais registradas (ADR 0016). Para cada hora e sentido, o total de embarques do ponto (das estimativas) é distribuído entre as viagens que passaram ali naquela hora, proporcionalmente ao peso daquela viagem ("TOTAL USUARIOS"). Após calcular o embarque rateado, aplica-se a taxa de desembarque histórica sobre a lotação do momento, gerando as colunas finais de sobe, desce e carga contínua veículo-a-veículo. Essa é a base do simulador NSGA-II.
"""

import os
import pandas as pd
import numpy as np
from PARAMETROS import LINHAS_ALVO

# --- Caminhos ---
DIR_MCO        = "data/02_intermed/mco_linhas"
DIR_EST        = "data/02_intermed/linha_linha/estimativas_linha"
DIR_TAXAS      = "data/02_intermed/linha_linha/taxas_desembarque"
DIR_OUTPUT     = "data/03_processed"

TIPOS_DIA      = ["util"]   # ADR 0015: apenas dias úteis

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


def carregar_taxas(linha_id: str, tipo_dia: str) -> pd.DataFrame:
    path = os.path.join(DIR_TAXAS, linha_id, f"{tipo_dia}.csv")
    if not os.path.exists(path):
        return pd.DataFrame()
    df = pd.read_csv(path, sep=";")
    df.columns = df.columns.str.strip()
    df["Rota"] = df["Rota"].str.strip()
    df["Sequencia do PED"] = pd.to_numeric(df["Sequencia do PED"], errors="coerce")
    df["Hora Viagem"] = df["Hora Viagem"].str.strip()
    df["hora"] = df["Hora Viagem"].str.split(":").str[0].astype(int, errors="ignore")
    df["hora"] = pd.to_numeric(df["hora"], errors="coerce")
    df["Taxa_Desembarque"] = pd.to_numeric(df["Taxa_Desembarque"], errors="coerce").fillna(0)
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
# Tabela de taxas médias por (hora, Rota, PED) com fallback diário
# ---------------------------------------------------------------------------

def construir_lookup_taxas(df_taxas: pd.DataFrame):
    """
    Retorna dois dicts de lookup:
      taxa_hora[(hora, rota, seq)] -> float
      taxa_dia[(rota, seq)]        -> float  (fallback)
    """
    taxa_hora = (
        df_taxas.groupby(["hora", "Rota", "Sequencia do PED"])["Taxa_Desembarque"]
        .mean()
        .to_dict()
    )
    taxa_dia = (
        df_taxas.groupby(["Rota", "Sequencia do PED"])["Taxa_Desembarque"]
        .mean()
        .to_dict()
    )
    return taxa_hora, taxa_dia


# ---------------------------------------------------------------------------
# Simulação ponto-a-ponto
# ---------------------------------------------------------------------------

def simular_viagem(viagem_row, df_est_rota, taxa_hora, taxa_dia, rota):
    """
    Simula carga ponto-a-ponto para UMA viagem.
    Retorna lista de dicts (um por PED).
    """
    hora    = viagem_row["hora"]
    peso    = viagem_row["peso"]
    hora_col = str(hora)

    seqs = sorted(df_est_rota.index.tolist())
    carga_atual = 0.0
    registros = []

    for seq in seqs:
        # Embarques: estimativa total da hora * peso proporcional desta viagem
        if hora_col in df_est_rota.columns and seq in df_est_rota.index:
            embarques = float(df_est_rota.loc[seq, hora_col]) * peso
        else:
            embarques = 0.0

        # Taxa de desembarque: específica da hora, ou fallback do dia
        taxa = taxa_hora.get((hora, rota, seq),
               taxa_dia.get((rota, seq), 0.0))

        desembarques = carga_atual * taxa
        carga_atual  = max(0.0, carga_atual - desembarques)

        carga_atual += embarques

        registros.append({
            "VIAGEM":             str(viagem_row["VIAGEM"]),
            "SAIDA":              str(viagem_row["SAIDA"]),
            "SENTIDO":            viagem_row["SENTIDO"],
            "VEICULO":            viagem_row.get("VEICULO", ""),
            "TOTAL_USUARIOS_MCO": viagem_row["TOTAL USUARIOS"],
            "Sequencia_PED":      int(seq),
            "Embarques":          round(embarques, 4),
            "Desembarques":       round(desembarques, 4),
            "Carga_Veiculo":      round(carga_atual, 4),
        })

    return registros


# ---------------------------------------------------------------------------
# Orquestrador por linha/tipo_dia
# ---------------------------------------------------------------------------

def processar(linha_id: str, tipo_dia: str):
    df_mco  = carregar_mco(linha_id, tipo_dia)
    df_est  = carregar_estimativas(linha_id, tipo_dia)
    df_tax  = carregar_taxas(linha_id, tipo_dia)

    if df_mco.empty:
        print(f"  [{tipo_dia}] MCO vazio. Pulando.")
        return
    if df_est.empty:
        print(f"  [{tipo_dia}] Estimativas vazias. Pulando.")
        return
    if df_tax.empty:
        print(f"  [{tipo_dia}] Taxas vazias. Pulando.")
        return

    print(f"  [{tipo_dia}] MCO: {len(df_mco)} viagens")

    df_mco = calcular_pesos(df_mco)
    taxa_hora, taxa_dia = construir_lookup_taxas(df_tax)

    resultados = []

    for _, viagem_row in df_mco.iterrows():
        sentido = viagem_row["SENTIDO"]
        rota    = MAPA_SENTIDO_ROTA.get(sentido)
        if rota is None:
            continue

        df_est_rota = df_est[df_est["Rota"] == rota].set_index("Seq")
        if df_est_rota.empty:
            continue

        resultados.extend(simular_viagem(viagem_row, df_est_rota, taxa_hora, taxa_dia, rota))

    if not resultados:
        print(f"  [{tipo_dia}] Sem resultados.")
        return

    df_res = pd.DataFrame(resultados)
    out_dir = os.path.join(DIR_OUTPUT, linha_id)
    os.makedirs(out_dir, exist_ok=True)
    out_file = os.path.join(out_dir, f"{tipo_dia}_viagens.csv")
    df_res.to_csv(out_file, sep=";", index=False, encoding="utf-8-sig")

    max_carga = df_res["Carga_Veiculo"].max()
    print(f"  [{tipo_dia}] Salvo: {out_file} | {len(df_res):,} registros | Carga máx: {max_carga:.1f}")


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
