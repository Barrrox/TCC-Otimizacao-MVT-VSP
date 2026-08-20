"""
demanda_viagem_knn.py
---------------------
Para cada viagem real do MCO, calcula a carga (passageiros) em cada PED
usando o método KNN (merge_asof) para parear com as amostras do Sobe/Desce.

Pipeline por linha/tipo_dia:
  1. Le MCO filtrado (02_intermed/mco_linhas/<linha>/<tipo_dia>.csv)
  2. Le taxas de desembarque (02_intermed/linha_linha/taxas_desembarque/)
  3. Le estimativas de embarque (02_intermed/linha_linha/estimativas_linha/)
  4. KNN: para cada viagem MCO, encontra amostra Sobe/Desce de horario mais proximo
     por sentido, com tolerancia de 60 minutos.
  5. Normaliza embarques horarios: divide pelo numero de viagens MCO naquela
     hora+sentido+dia para obter embarque medio por corrida.
  6. Simula carga ponto-a-ponto com Encadeamento das viagens (estado continuo Ida->Volta).
  7. Salva resultado em data/03_processed/<linha>/<tipo_dia>_viagens.csv

Colunas da saida:
  VIAGEM, SAIDA, SENTIDO, VEICULO, TOTAL_USUARIOS_MCO,
  Sequencia_PED, Embarques, Desembarques, Carga_Veiculo,
  VIAGEM_SD_PAREADA, DIFF_MIN_KNN

Mapeamento de sentido:
  MCO SENTIDO='Ida'   <-> Rota 'Pc1->Pc2' nas taxas/estimativas
  MCO SENTIDO='Volta' <-> Rota 'Pc2->Pc1' nas taxas/estimativas
"""

import os
import pandas as pd
import numpy as np
from PARAMETROS import LINHAS_ALVO

# --- Caminhos ---
DIR_MCO_INTERMED   = "data/02_intermed/mco_linhas"
DIR_TAXAS          = "data/02_intermed/linha_linha/taxas_desembarque"
DIR_ESTIMATIVAS    = "data/02_intermed/linha_linha/estimativas_linha"
DIR_OUTPUT         = "data/03_processed"

TOLERANCIA_KNN     = pd.Timedelta("60min")
TIPOS_DIA          = ["util", "sabado", "domingo"]

# Sentido MCO -> Rota nas planilhas de taxas/estimativas
MAPA_SENTIDO_ROTA = {
    "Ida":   "Pc1->Pc2",
    "Volta": "Pc2->Pc1",
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def normaliza_rota(val: str) -> str:
    """'Pc1->Pc2', 'Pc1-\u003ePc2' -> 'Pc1->Pc2' (remove variacao de encoding)."""
    return str(val).replace("\\u003e", ">").strip()


def carregar_taxas(linha_id: str, tipo_dia: str) -> pd.DataFrame:
    """
    Carrega taxas de desembarque por PED.
    Retorna DataFrame com colunas:
      hora_amostra (datetime), Rota, Sequencia_PED, Taxa_Desembarque
    """
    path = os.path.join(DIR_TAXAS, linha_id, f"{tipo_dia}.csv")
    if not os.path.exists(path):
        return pd.DataFrame()

    df = pd.read_csv(path, sep=";")
    df.columns = df.columns.str.strip()
    df["Rota"] = df["Rota"].apply(normaliza_rota)
    df["Sequencia do PED"] = pd.to_numeric(df["Sequencia do PED"], errors="coerce")

    # Converter 'Hora Viagem' (ex: '08:30 ') para datetime usando data de referencia
    REF = "2000-01-01 "
    df["hora_amostra"] = pd.to_datetime(
        REF + df["Hora Viagem"].str.strip(), format="%Y-%m-%d %H:%M", errors="coerce"
    )
    df = df.dropna(subset=["hora_amostra"])
    df = df.sort_values("hora_amostra").reset_index(drop=True)
    return df


def carregar_estimativas(linha_id: str, tipo_dia: str) -> pd.DataFrame:
    """
    Carrega estimativas de embarque por hora (colunas 0..23) por PED/Rota.
    """
    path = os.path.join(DIR_ESTIMATIVAS, linha_id, f"{tipo_dia}.csv")
    if not os.path.exists(path):
        return pd.DataFrame()

    df = pd.read_csv(path, sep=";")
    df.columns = df.columns.str.strip()
    df["Rota"] = df["Rota"].apply(normaliza_rota)
    return df


def carregar_mco(linha_id: str, tipo_dia: str) -> pd.DataFrame:
    path = os.path.join(DIR_MCO_INTERMED, linha_id, f"{tipo_dia}.csv")
    if not os.path.exists(path):
        return pd.DataFrame()

    df = pd.read_csv(path, sep=";")
    df["SAIDA"] = pd.to_datetime(df["SAIDA"], errors="coerce")
    df = df.dropna(subset=["SAIDA"])
    df = df.sort_values("SAIDA").reset_index(drop=True)
    return df


def knn_parear_taxas(
    df_mco: pd.DataFrame,
    df_taxas: pd.DataFrame,
    sentido: str,
) -> pd.DataFrame:
    """
    Para um sentido (Ida ou Volta), faz merge_asof entre viagens MCO
    e amostras do Sobe/Desce mais proximas no horario.

    Retorna df_mco enriquecido com coluna 'hora_amostra_sd' e 'diff_min'.
    """
    rota = MAPA_SENTIDO_ROTA[sentido]

    df_mco_s = df_mco[df_mco["SENTIDO"] == sentido].copy()
    if df_mco_s.empty:
        return df_mco_s

    # Amostras unicas de horario para esse sentido
    df_tax_s = df_taxas[df_taxas["Rota"] == rota].copy()
    if df_tax_s.empty:
        df_mco_s["hora_amostra_sd"] = pd.NaT
        df_mco_s["diff_min"] = np.nan
        return df_mco_s

    # Normalizar hora MCO para mesma data de referencia que taxas (2000-01-01)
    REF_DATE = pd.Timestamp("2000-01-01")
    df_mco_s["hora_ref"] = df_mco_s["SAIDA"].apply(
        lambda t: REF_DATE.replace(hour=t.hour, minute=t.minute, second=0)
    )
    df_mco_s = df_mco_s.sort_values("hora_ref").reset_index(drop=True)

    # Amostras de horario unicas (sem duplicatas)
    amostras_unicas = df_tax_s[["hora_amostra"]].drop_duplicates().sort_values("hora_amostra")

    # KNN via merge_asof
    df_pareado = pd.merge_asof(
        df_mco_s,
        amostras_unicas,
        left_on="hora_ref",
        right_on="hora_amostra",
        direction="nearest",
        tolerance=TOLERANCIA_KNN,
    )

    df_pareado["diff_min"] = (
        (df_pareado["hora_ref"] - df_pareado["hora_amostra"])
        .dt.total_seconds() / 60
    ).abs()

    return df_pareado


def calcular_n_viagens_por_hora(df_mco: pd.DataFrame, sentido: str) -> dict:
    """
    Calcula, para cada hora, o numero medio de viagens por dia
    (total_viagens_mes / n_dias_distintos_no_mes).
    Usado para normalizar embarques horarios.
    """
    df_s = df_mco[df_mco["SENTIDO"] == sentido].copy()
    n_dias = df_s["VIAGEM"].nunique()
    if n_dias == 0:
        return {}

    df_s["hora"] = df_s["SAIDA"].dt.hour
    contagem = df_s.groupby("hora").size()
    # Divide pelo numero de dias para ter media diaria
    return (contagem / n_dias).to_dict()


# ---------------------------------------------------------------------------
# Core: simular carga viagem-a-viagem
# ---------------------------------------------------------------------------

def simular_linha(linha_id: str, tipo_dia: str):
    print(f"\n  [{tipo_dia}] Carregando dados...")

    df_mco   = carregar_mco(linha_id, tipo_dia)
    df_taxas = carregar_taxas(linha_id, tipo_dia)
    df_est   = carregar_estimativas(linha_id, tipo_dia)

    if df_mco.empty:
        print(f"  [{tipo_dia}] MCO vazio. Pulando.")
        return
    if df_taxas.empty:
        print(f"  [{tipo_dia}] Taxas vazias. Pulando.")
        return
    if df_est.empty:
        print(f"  [{tipo_dia}] Estimativas vazias. Pulando.")
        return

    print(f"  [{tipo_dia}] MCO: {len(df_mco)} viagens | Taxas: {len(df_taxas)} amostras PED")

    # --- KNN por sentido ---
    frames_pareados = []
    cobertura_report = {}
    for sentido in ["Ida", "Volta"]:
        df_p = knn_parear_taxas(df_mco, df_taxas, sentido)
        if df_p.empty:
            continue
        total = len(df_p)
        pareados = df_p["hora_amostra"].notna().sum()
        orfaos   = total - pareados
        cobertura_report[sentido] = (total, pareados, orfaos)
        frames_pareados.append(df_p)

    if not frames_pareados:
        print(f"  [{tipo_dia}] Nenhuma viagem pareada. Pulando.")
        return

    # Relatorio KNN
    print(f"\n  --- Relatorio KNN ({tipo_dia}) ---")
    for sentido, (tot, par, orf) in cobertura_report.items():
        pct = (par / tot * 100) if tot > 0 else 0
        print(f"  {sentido:5s}: {tot:4d} viagens | Pareadas: {par:4d} ({pct:.1f}%) | Orfas: {orf:3d}")

    df_mco_pareado = pd.concat(frames_pareados).sort_values("SAIDA").reset_index(drop=True)

    # --- Normalizacao de embarques ---
    # n_viagens_hora: media de viagens por hora por dia (para distribuir embarques)
    n_viagens_hora = {}
    for sentido in ["Ida", "Volta"]:
        n_viagens_hora[sentido] = calcular_n_viagens_por_hora(df_mco, sentido)

    rota_map_inv = {v: k for k, v in MAPA_SENTIDO_ROTA.items()}

    # --- Simular carga ponto-a-ponto ---
    resultados = []
    carga_atual = 0.0  # Encadeamento das viagens: estado continuo entre viagens

    # Agrupar por data real da viagem para respeitar Encadeamento das viagens diario
    # Dentro de cada dia: ordem Ida -> Volta -> Ida -> Volta ...
    df_mco_pareado["data_viagem"] = df_mco_pareado["SAIDA"].dt.date
    dias = sorted(df_mco_pareado["data_viagem"].unique())

    for dia in dias:
        df_dia = df_mco_pareado[df_mco_pareado["data_viagem"] == dia].sort_values("SAIDA")
        carga_atual = 0.0  # Reseta por dia (cada dia e um ciclo independente)

        for _, viagem_row in df_dia.iterrows():
            sentido      = viagem_row["SENTIDO"]
            hora_saida   = viagem_row["SAIDA"].hour
            hora_amostra = viagem_row.get("hora_amostra", pd.NaT)
            diff_min     = viagem_row.get("diff_min", np.nan)
            rota         = MAPA_SENTIDO_ROTA[sentido]

            # Embarques estimados naquela hora para essa rota
            df_est_rota = df_est[df_est["Rota"] == rota].set_index("Seq")
            hora_col    = str(hora_saida)

            # N medio de viagens nessa hora (para normalizar)
            n_viagens = n_viagens_hora.get(sentido, {}).get(hora_saida, 1.0)
            if n_viagens <= 0:
                n_viagens = 1.0

            # Taxas para o horario pareado
            if pd.notna(hora_amostra):
                df_tax_viagem = df_taxas[
                    (df_taxas["Rota"] == rota) &
                    (df_taxas["hora_amostra"] == hora_amostra)
                ].set_index("Sequencia do PED")
            else:
                # Orfao: usa media do dia para esse sentido
                df_tax_viagem = df_taxas[df_taxas["Rota"] == rota].groupby(
                    "Sequencia do PED"
                )["Taxa_Desembarque"].mean().rename("Taxa_Desembarque").to_frame()

            # Sequencia de PEDs ordenada
            seqs = sorted(df_est_rota.index.tolist())

            for seq in seqs:
                # Embarques nesse PED nessa hora / n_viagens = embarque desta corrida
                if hora_col in df_est_rota.columns and seq in df_est_rota.index:
                    embarques_hora = float(df_est_rota.loc[seq, hora_col])
                else:
                    embarques_hora = 0.0

                embarques = embarques_hora / n_viagens

                # Taxa de desembarque
                if seq in df_tax_viagem.index:
                    taxa = float(df_tax_viagem.loc[seq, "Taxa_Desembarque"])
                else:
                    taxa = 0.0

                carga_atual += embarques
                desembarques = carga_atual * taxa
                carga_atual  = max(0.0, carga_atual - desembarques)

                resultados.append({
                    "VIAGEM":             str(viagem_row["VIAGEM"]),
                    "SAIDA":              str(viagem_row["SAIDA"]),
                    "SENTIDO":            sentido,
                    "VEICULO":            viagem_row.get("VEICULO", ""),
                    "TOTAL_USUARIOS_MCO": viagem_row.get("TOTAL USUARIOS", ""),
                    "Sequencia_PED":      int(seq),
                    "Embarques":          round(embarques, 4),
                    "Desembarques":       round(desembarques, 4),
                    "Carga_Veiculo":      round(carga_atual, 4),
                    "HORA_AMOSTRA_SD":    str(hora_amostra) if pd.notna(hora_amostra) else "ORFAO",
                    "DIFF_MIN_KNN":       round(diff_min, 1) if pd.notna(diff_min) else -1,
                })

    if not resultados:
        print(f"  [{tipo_dia}] Nenhum resultado gerado.")
        return

    df_res = pd.DataFrame(resultados)

    # Salvar
    out_dir  = os.path.join(DIR_OUTPUT, linha_id)
    os.makedirs(out_dir, exist_ok=True)
    out_file = os.path.join(out_dir, f"{tipo_dia}_viagens.csv")
    df_res.to_csv(out_file, sep=";", index=False, encoding="utf-8-sig")

    # Relatorio final
    max_carga   = df_res["Carga_Veiculo"].max()
    orfaos_pct  = (df_res["HORA_AMOSTRA_SD"] == "ORFAO").sum() / len(df_res) * 100
    print(f"\n  [{tipo_dia}] Salvo: {out_file}")
    print(f"  [{tipo_dia}] {len(df_res):,} registros | Carga maxima: {max_carga:.1f} pass | Orfaos PED: {orfaos_pct:.1f}%")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print("=== demanda_viagem_knn.py ===")
    print(f"Linhas-alvo: {LINHAS_ALVO}")
    print(f"Tolerancia KNN: {TOLERANCIA_KNN}\n")

    for linha_id in LINHAS_ALVO:
        print(f"\n[{linha_id}] Iniciando...")
        for tipo_dia in TIPOS_DIA:
            simular_linha(linha_id, tipo_dia)

    print("\n=== Finalizado ===")


if __name__ == "__main__":
    main()
