""" Filtra o MCO (Movimento de Catraca) extraindo apenas viagens produtivas válidas.

Dependências:
  Nenhuma (ponto de partida do pipeline MCO).

Entradas:
  data/01_raw/MCO_20240502_20240531.csv (ou similar definido em PARAMETROS.py)

Saídas:
  data/02_intermed/mco_linhas/<linha_id>/<tipo_dia>.csv
  
Schema da Saída:
  [VIAGEM, LINHA, SUBLINHA, PC, SAIDA, CHEGADA, TIPO DIA, TOTAL USUARIOS, VEICULO, SENTIDO]

Filtros/Premissas:
  - Mantém apenas PC ∈ {1, 2} (Ignora viagens ociosas e transferências)
  - Ignora viagens com catraca zerada (TOTAL USUARIOS = 0)
  - Ignora viagens com ocorrências/falhas registradas
  - Datas em formato completo na coluna SAIDA

Metodologia (ADRs relacionados):
  Lê o dump massivo da Prefeitura e segmenta apenas os registros vitais para a otimização. O código limpa os dados, cria a coluna de SENTIDO baseada no PC, e fatia o dataset em arquivos menores agrupados por Linha e Tipo de Dia (útil, sábado, domingo). Isso reduz o uso de memória e viabiliza a execução isolada por escopo.
"""

import os
import pandas as pd
from PARAMETROS import CAMINHOS, LINHAS_ALVO

OUTPUT_BASE = "data/02_intermed/mco_linhas"

# TIPO DIA numérico -> label string
MAPA_TIPO_DIA = {
    "1": "domingo",
    "7": "sabado",
    "8": "util",
}

# Colunas a manter no intermediário
COLUNAS_MANTER = [
    "VIAGEM", "LINHA", "SUBLINHA", "PC",
    "SAIDA", "CHEGADA", "TIPO DIA", "TOTAL USUARIOS", "VEICULO",
]


def parse_linha_id(linha_id: str) -> tuple[str, str]:
    """'4802A_05' -> ('4802A', '5')"""
    partes = linha_id.split("_")
    linha_base = partes[0]
    sublinha = str(int(partes[1]))  # '05' -> '5'
    return linha_base, sublinha


def carregar_mco(path: str) -> pd.DataFrame:
    print(f"[MCO] Lendo arquivo: {path}")
    df = pd.read_csv(path, sep=";", encoding="latin1", dtype=str)
    df.columns = df.columns.str.strip()
    # Strip em colunas críticas
    for col in ["LINHA", "SUBLINHA", "PC", "OCORRENCIA", "TIPO DIA", "TOTAL USUARIOS"]:
        if col in df.columns:
            df[col] = df[col].str.strip()
    print(f"[MCO] {len(df):,} linhas totais carregadas.")
    return df


def filtrar_produtivas(df: pd.DataFrame) -> pd.DataFrame:
    """Remove ociosas, transferências, viagens sem passageiros e com ocorrência."""
    antes = len(df)

    # PC produtivo
    df = df[df["PC"].isin(["1", "2"])]

    # Sem ocorrência (campo vazio ou apenas espaços)
    df = df[df["OCORRENCIA"].fillna("").str.strip() == ""]

    # TOTAL USUARIOS > 0
    df["TOTAL USUARIOS"] = pd.to_numeric(df["TOTAL USUARIOS"], errors="coerce").fillna(0)
    df = df[df["TOTAL USUARIOS"] > 0]

    depois = len(df)
    print(f"[FILTRO] {antes:,} -> {depois:,} viagens produtivas ({antes - depois:,} removidas).")
    return df


def main():
    os.makedirs(OUTPUT_BASE, exist_ok=True)

    df_mco = carregar_mco(CAMINHOS.FILE_MCO)
    df_mco = filtrar_produtivas(df_mco)

    print(f"\n[INFO] Linhas-alvo: {LINHAS_ALVO}")
    print(f"[INFO] Tipos de dia mapeados: {MAPA_TIPO_DIA}\n")

    for linha_id in LINHAS_ALVO:
        linha_base, sublinha = parse_linha_id(linha_id)

        mask = (df_mco["LINHA"] == linha_base) & (df_mco["SUBLINHA"] == sublinha)
        df_linha = df_mco[mask].copy()

        if df_linha.empty:
            print(f"[{linha_id}] AVISO: nenhum registro produtivo encontrado no MCO.")
            continue

        print(f"[{linha_id}] {len(df_linha):,} viagens produtivas encontradas.")

        out_dir = os.path.join(OUTPUT_BASE, linha_id)
        os.makedirs(out_dir, exist_ok=True)

        for tipo_num, tipo_label in MAPA_TIPO_DIA.items():
            df_td = df_linha[df_linha["TIPO DIA"] == tipo_num].copy()

            # Manter só colunas úteis (intersecção com o que existe)
            cols = [c for c in COLUNAS_MANTER if c in df_td.columns]
            df_td = df_td[cols]

            # Converter SAIDA para datetime-like para permitir sort e KNN depois
            df_td["SAIDA"] = pd.to_datetime(
                df_td["VIAGEM"].str.strip() + " " + df_td["SAIDA"].str.strip(),
                dayfirst=True,
                errors="coerce",
            )

            # Derivar coluna sentido a partir de PC
            df_td["SENTIDO"] = df_td["PC"].map({"1": "Ida", "2": "Volta"})

            # Ordenar por SAIDA para merge_asof funcionar depois
            df_td = df_td.sort_values("SAIDA").reset_index(drop=True)

            out_file = os.path.join(out_dir, f"{tipo_label}.csv")
            df_td.to_csv(out_file, sep=";", index=False, encoding="utf-8-sig")

            print(
                f"  [{tipo_label:7s}] {len(df_td):4d} viagens -> {out_file}"
            )

        print()

    print("=== filtrar_mco.py finalizado ===")


if __name__ == "__main__":
    main()
