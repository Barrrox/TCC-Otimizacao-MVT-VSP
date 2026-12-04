"""
rodar_multi_seed.py
-------------------
Orquestrador de execuções independentes do NSGA-II (multi-seed).

Para cada (seed, linha) roda `src.main.otimizar_linha` e salva todos os artefatos
normais (raw_data.csv, history.npz, plots, relatorio.md, resumo.json) em:

    out_multi_seed/<timestamp>/
        metadata.json
        seed_01/<linha>/...
        seed_02/<linha>/...
        ...

A pasta `out/` (run oficial, lida por dashboard/validação) NÃO é tocada.

Paralelismo: cada tarefa (seed, linha) roda em um processo separado
(ProcessPoolExecutor). Não há estado compartilhado entre tarefas.

Retomada: use --run-dir <pasta existente>; tarefas com resumo.json já gravado são puladas.

Uso:
    python otimizacao/rodar_multi_seed.py                       # 10 seeds x 4 linhas
    python otimizacao/rodar_multi_seed.py --workers 6
    python otimizacao/rodar_multi_seed.py --seeds 1 2 --linhas 638_01
    python otimizacao/rodar_multi_seed.py --run-dir otimizacao/out_multi_seed/<timestamp>   # retomar
"""

import argparse
import contextlib
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
for _p in (RAIZ, AQUI, os.path.join(AQUI, "src")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from src.PARAMETROS import LINHAS, SEEDS, POP_SIZE, N_GEN, FTOL, PERIOD, caminho_pkl
from src.resultado_manager import salvar_metadata

OUT_MULTI = os.path.join(AQUI, "out_multi_seed")

# Custo relativo aproximado por geração (n_ciclos * n_paradas): linhas pesadas primeiro
# para melhor balanceamento de carga entre processos.
ORDEM_CUSTO = ["4802A_05", "8350_02", "3030_01", "638_01"]

_DADOS = None  # cache do pkl por processo


def dir_tarefa(run_dir: str, seed: int, linha: str) -> str:
    return os.path.join(run_dir, f"seed_{seed:02d}", linha)


def _executar_tarefa(run_dir: str, seed: int, linha: str) -> dict:
    """Executa uma tarefa (seed, linha) num processo worker. Log em execucao.log."""
    import matplotlib
    matplotlib.use("Agg")

    from src.main import carregar_dados, otimizar_linha

    global _DADOS
    if _DADOS is None:
        _DADOS = carregar_dados()

    dir_linha = dir_tarefa(run_dir, seed, linha)
    os.makedirs(dir_linha, exist_ok=True)
    timestamp = f"{os.path.basename(run_dir)}/seed_{seed:02d}"

    with open(os.path.join(dir_linha, "execucao.log"), "w", encoding="utf-8") as log, \
            contextlib.redirect_stdout(log):
        return otimizar_linha(linha, _DADOS, seed, dir_linha, timestamp, verbose=True)


def main():
    ap = argparse.ArgumentParser(description="Execuções independentes NSGA-II (multi-seed)")
    ap.add_argument("--seeds", type=int, nargs="+", default=SEEDS)
    ap.add_argument("--linhas", nargs="+", default=LINHAS)
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--run-dir", default=None, help="Pasta existente para retomar a execução")
    args = ap.parse_args()

    novo = args.run_dir is None
    run_dir = os.path.abspath(args.run_dir) if args.run_dir else os.path.join(
        OUT_MULTI, datetime.now().strftime("%Y%m%d_%H%M%S"))
    os.makedirs(run_dir, exist_ok=True)

    if novo:
        salvar_metadata(run_dir, {
            "timestamp_inicio": datetime.now(),
            "linhas": args.linhas,
            "seeds": args.seeds,
            "pop_size": POP_SIZE,
            "n_gen": N_GEN,
            "ftol": FTOL,
            "period": PERIOD,
            "caminho_pkl": caminho_pkl,
        })

    linhas_ord = sorted(args.linhas, key=lambda l: ORDEM_CUSTO.index(l) if l in ORDEM_CUSTO else 99)
    tarefas = [(s, l) for l in linhas_ord for s in args.seeds]
    pendentes = [(s, l) for s, l in tarefas
                 if not os.path.exists(os.path.join(dir_tarefa(run_dir, s, l), "resumo.json"))]

    print(f"Run dir: {run_dir}")
    print(f"Tarefas: {len(tarefas)} | já concluídas: {len(tarefas) - len(pendentes)} | "
          f"pendentes: {len(pendentes)} | workers: {args.workers}")
    if not pendentes:
        print("Nada a executar.")
        return

    t0 = time.time()
    concluidas = 0
    falhas = []
    with ProcessPoolExecutor(max_workers=min(args.workers, len(pendentes))) as pool:
        futuros = {pool.submit(_executar_tarefa, run_dir, s, l): (s, l) for s, l in pendentes}
        for fut in as_completed(futuros):
            s, l = futuros[fut]
            try:
                r = fut.result()
                concluidas += 1
                print(f"[{concluidas}/{len(pendentes)}] seed {s:02d} | {l}: "
                      f"{r['n_gen_executadas']} ger., {r['exec_time_s']:.0f}s, "
                      f"early_stop={r['parou_por_early_stop']}", flush=True)
            except Exception as e:  # noqa: BLE001
                falhas.append((s, l))
                print(f"[FALHA] seed {s:02d} | {l}: {e!r}", flush=True)

    print(f"\nFinalizado em {(time.time() - t0) / 60:.1f} min. Falhas: {len(falhas)}")
    if falhas:
        print("Reexecute com --run-dir para retomar as tarefas que falharam.")
    print(f"Consolide com: python otimizacao/consolidar_multi_seed.py --run-dir \"{run_dir}\"")


if __name__ == "__main__":
    main()
