"""
resultado_manager.py
--------------------
Responsável por:
  - Criar a estrutura de diretórios de output para cada run: out/YYYYMMDD_HHMMSS/<linha>/
  - Persistir metadados da run (hiperparâmetros) em metadata.json.
  - Salvar dados brutos (X, F) em raw_data.csv, desacoplando plots dos dados.
"""

import os
import json
import csv
from datetime import datetime


def criar_estrutura_out(linhas: list[str], base_dir: str, run_dir: str | None = None) -> dict[str, str]:
    """
    Cria a estrutura de diretórios para a run atual.

    Estrutura criada:
        <base_dir>/out/YYYYMMDD_HHMMSS/
            metadata.json
            <linha_1>/
            <linha_2>/
            ...

    Args:
        linhas (list[str]): Lista de identificadores de linhas a serem processadas.
        base_dir (str): Diretório raiz de `otimizacao/`.
        run_dir (str | None): Se informado, usa este diretório como raiz da run
                              (ex: execuções multi-seed) em vez de out/<timestamp>.

    Returns:
        dict[str, str]: Dicionário mapeando cada linha ao seu diretório de saída.
                        Inclui chave especial "__run_dir__" com o diretório raiz da run.
    """
    if run_dir is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        run_dir = os.path.join(base_dir, "out", timestamp)

    caminhos = {"__run_dir__": run_dir}
    for linha in linhas:
        caminho_linha = os.path.join(run_dir, linha)
        os.makedirs(caminho_linha, exist_ok=True)
        caminhos[linha] = caminho_linha

    return caminhos


def salvar_metadata(run_dir: str, metadados: dict) -> None:
    """
    Salva os hiperparâmetros e configurações da run em metadata.json.
    Essencial para reprodutibilidade dos experimentos.

    Args:
        run_dir (str): Diretório raiz da run (out/YYYYMMDD_HHMMSS/).
        metadados (dict): Dicionário com os hiperparâmetros da run.
                          Ex: {"pop_size": 100, "n_gen": 50, "linhas": [...], ...}
    """
    caminho = os.path.join(run_dir, "metadata.json")
    metadados_serializavel = {
        k: (v.isoformat() if isinstance(v, datetime) else v)
        for k, v in metadados.items()
    }
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(metadados_serializavel, f, indent=2, ensure_ascii=False)
    print(f"  [Out] metadata.json salvo em: {caminho}")


def salvar_raw_data(dir_linha: str, X: list, F: list) -> None:
    """
    Salva os dados brutos da Frente de Pareto (cromossomos e objetivos) em raw_data.csv.

    Isso permite regerar qualquer gráfico ou análise futura sem reexecutar o NSGA-II.
    Cada linha do CSV representa uma solução não-dominada da fronteira.

    Estrutura do CSV:
        colunas cromossomo: x_0, x_1, ..., x_n  (tipo de ônibus por ciclo)
        colunas objetivo:   f1_custo, f2_desconforto

    Args:
        dir_linha (str): Caminho do diretório de output da linha.
        X (list):        Matriz de cromossomos (soluções da Frente de Pareto).
        F (list):        Matriz de objetivos correspondente a X.
    """
    caminho = os.path.join(dir_linha, "raw_data.csv")
    n_vars = len(X[0])

    cabecalho_x = [f"x_{i}" for i in range(n_vars)]
    cabecalho_f = ["f1_custo", "f2_desconforto"]
    cabecalho = cabecalho_x + cabecalho_f

    with open(caminho, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(cabecalho)
        for cromossomo, objetivos in zip(X, F):
            linha_csv = list(cromossomo) + list(objetivos)
            writer.writerow(linha_csv)

    print(f"  [Out] raw_data.csv salvo em: {caminho} ({len(X)} soluções)")


def salvar_historico_iteracoes(dir_linha: str, history: list) -> None:
    """
    Salva o historico completo da populacao (X e F) de todas as geracoes em history.npz.

    Permite gerar graficos e validacoes (convergencia, estabilidade, sensibilidade)
    sem reexecutar o NSGA-II.

    Chaves do arquivo .npz:
        n_gen:      numero de geracoes salvas
        n_eval:     array (n_gen,) com avaliacoes acumuladas ate cada geracao
        F_<i>:      matriz (pop x n_obj) de objetivos da populacao na geracao i
        X_<i>:      matriz (pop x n_ciclos) de cromossomos da populacao na geracao i
        F_opt_<i>:  objetivos nao-dominados (frente) da geracao i
        X_opt_<i>:  cromossomos nao-dominados da geracao i

    Args:
        dir_linha (str): Diretorio de output da linha (dentro de out/<timestamp>/).
        history (list):  `resultado.history` do pymoo (requer save_history=True).
    """
    import numpy as np

    dados = {"n_gen": np.array(len(history)),
             "n_eval": np.array([alg.evaluator.n_eval for alg in history])}

    for i, alg in enumerate(history):
        dados[f"F_{i}"] = alg.pop.get("F")
        dados[f"X_{i}"] = alg.pop.get("X")
        dados[f"F_opt_{i}"] = alg.opt.get("F")
        dados[f"X_opt_{i}"] = alg.opt.get("X")

    caminho = os.path.join(dir_linha, "history.npz")
    np.savez_compressed(caminho, **dados)
    print(f"  [Out] history.npz salvo em: {caminho} ({len(history)} geracoes)")
