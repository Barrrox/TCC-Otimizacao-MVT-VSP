"""
analisar_sensibilidade.py
-------------------------
Analisa o efeito de PENALIDADE_SOBRA nas 4 linhas.
"""

import os
import sys
import pickle

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = os.path.dirname(os.path.abspath(__file__))
OTIMIZACAO_DIR = os.path.abspath(os.path.join(AQUI, "..", "..", "otimizacao"))
RAIZ_REPO = os.path.abspath(os.path.join(OTIMIZACAO_DIR, ".."))
sys.path.insert(0, RAIZ_REPO)
sys.path.insert(0, OTIMIZACAO_DIR)

import src.problema as modulo_problema
from src.problema import MVT_VSP
from src.PARAMETROS import caminho_pkl, PENALIDADE_SOBRA

LINHAS = ['3030_01']
FATORES = [1, 2, 3]
NOMES_TIPOS = ["Mini", "Convencional", "Padron", "Articulado"]
CORES_TIPOS = ["#9ecae1", "#6baed6", "#3182bd", "#08306b"]
OUT_DIR = os.path.join(AQUI, "out")


def carregar_frente_final(linha, fator):
    d = np.load(os.path.join(OUT_DIR, linha, f"fator_{fator}x", "history.npz"))
    n_gen = int(d["n_gen"])
    ultima = n_gen - 1
    return {
        "n_gen": n_gen,
        "n_eval": int(d["n_eval"][-1]),
        "X": d[f"X_opt_{ultima}"].astype(int),
        "F": d[f"F_opt_{ultima}"],
    }


def reavaliar(problema, X, penalidade):
    modulo_problema.PENALIDADE_SOBRA = penalidade
    F = np.zeros((len(X), 2))
    for i, x in enumerate(X):
        out = {}
        problema._evaluate(x, out)
        F[i] = out["F"]
    return F


def processar_linha(linha, dados, frota):
    problema = MVT_VSP(dados["dias"]["util"][linha], frota)
    capacidades = np.array([frota[t]["capacidade"] for t in range(4)])

    resultados = {}
    for fator in FATORES:
        r = carregar_frente_final(linha, fator)
        X = r["X"]
        contagens = np.array([(X == t).mean() for t in range(4)])
        capacidade_media_por_solucao = capacidades[X].mean(axis=1)
        r.update({
            "composicao": contagens,
            "cap_media": capacidade_media_por_solucao.mean(),
            "min_f1": r["F"][:, 0].min(),
            "F_base": reavaliar(problema, X, PENALIDADE_SOBRA),
        })
        i_conf = np.argmin(r["F"][:, 1])
        i_eco = np.argmin(r["F"][:, 0])
        r["cap_conforto"] = capacidades[X[i_conf]].mean()
        r["cap_economico"] = capacidades[X[i_eco]].mean()
        r["comp_conforto"] = np.array([(X[i_conf] == t).mean() for t in range(4)])
        resultados[fator] = r
    
    # --------- Gráfico 1: alocação ---------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    base = np.zeros(len(FATORES))
    for t in range(4):
        valores = np.array([resultados[f]["composicao"][t] for f in FATORES]) * 100
        ax1.bar([f"{f}x" for f in FATORES], valores, bottom=base, color=CORES_TIPOS[t], label=NOMES_TIPOS[t])
        base += valores
    ax1.set_ylabel("% médio de viagens por tipo")
    ax1.set_xlabel("Fator sobre PENALIDADE_SOBRA")
    ax1.set_title("Composição média de frota na frente")
    ax1.legend()

    ax2.plot([f"{f}x" for f in FATORES], [resultados[f]["cap_media"] for f in FATORES], "o-", label="Média da frente")
    ax2.plot([f"{f}x" for f in FATORES], [resultados[f]["cap_conforto"] for f in FATORES], "s--", label="Menor desconforto")
    ax2.plot([f"{f}x" for f in FATORES], [resultados[f]["cap_economico"] for f in FATORES], "^--", label="Menor custo")
    ax2.set_ylabel("Capacidade média por viagem (pass.)")
    ax2.set_xlabel("Fator sobre PENALIDADE_SOBRA")
    ax2.set_title("Capacidade média alocada")
    ax2.grid(True, alpha=0.3)
    ax2.legend()
    fig.suptitle(f"Sensibilidade — {linha}")
    fig.tight_layout()
    fig.savefig(os.path.join(AQUI, f"sensibilidade_alocacao_{linha}.png"), dpi=150)
    plt.close(fig)

    # --------- Gráfico 2: Pareto reavaliado ---------
    fig, ax = plt.subplots(figsize=(8, 6))
    for fator, cor in zip(FATORES, ["tab:blue", "tab:orange", "tab:red"]):
        F = resultados[fator]["F_base"]
        ordem = np.argsort(F[:, 0])
        ax.plot(F[ordem, 0], F[ordem, 1], marker='o', ms=4, lw=1, color=cor, alpha=0.7, label=f"{fator}x")
    ax.set_xlabel("f1 — Custo (R$)")
    ax.set_ylabel(f"f2 — Desconforto, reavaliado com {PENALIDADE_SOBRA}")
    ax.set_title(f"Frentes reavaliadas — {linha}")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(AQUI, f"sensibilidade_pareto_{linha}.png"), dpi=150)
    plt.close(fig)
    
    return resultados


def main():
    with open(caminho_pkl, "rb") as f:
        dados = pickle.load(f)
    frota = dados["parametros_frota"]

    todas_linhas_resultados = {}
    for linha in LINHAS:
        todas_linhas_resultados[linha] = processar_linha(linha, dados, frota)
    
    modulo_problema.PENALIDADE_SOBRA = PENALIDADE_SOBRA  # restaura

    # --------- Relatório Consolidado ---------
    md = [
        f"# Relatório Consolidado de Sensibilidade",
        "",
        f"- Penalidade base: {PENALIDADE_SOBRA}; fatores: {FATORES}",
        "- O f2 bruto inclui penalidade. Para comparabilidade, os gráficos de Pareto (`sensibilidade_pareto_*.png`) reavaliam a solução sob a mesma penalidade base.",
        "",
    ]

    for linha in LINHAS:
        resultados = todas_linhas_resultados[linha]
        caps = [resultados[f]["cap_media"] for f in FATORES]
        mins = [resultados[f]["min_f1"] for f in FATORES]
        mono_caps = all(b >= a - 1e-9 for a, b in zip(caps, caps[1:]))
        mono_mins = all(b >= a - 1e-9 for a, b in zip(mins, mins[1:]))

        md += [
            f"## Linha {linha}",
            f"- Crescimento monotônico de capacidade? **{'SIM' if mono_caps else 'NÃO'}**",
            f"- Crescimento monotônico de custo mínimo? **{'SIM' if mono_mins else 'NÃO'}**",
            "",
            "| Fator | Gerações | Soluções na frente | Mini % | Conv. % | Padron % | Artic. % | Cap. média | min f1 (R$) |",
            "|---|---|---|---|---|---|---|---|---|",
        ]
        for f in FATORES:
            r = resultados[f]
            c = r["composicao"] * 100
            md.append(f"| {f}x | {r['n_gen']} | {len(r['F'])} | {c[0]:.1f} | {c[1]:.1f} | {c[2]:.1f} | {c[3]:.1f} | {r['cap_media']:.2f} | {r['min_f1']:.2f} |")
        md.append("")

    md += [
        "## Conclusão / Hipótese Direcional",
        "A análise revela se há tendência da meta-heurística em favorecer ônibus maiores quando a punição aumenta.",
        "*(Se NÃO houver monotonicidade na maioria das rotas, o modelo é fracamente sensível ao parâmetro neste range.)*"
    ]

    with open(os.path.join(AQUI, "relatorio_sensibilidade.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md))
    
    print("Análise concluída. Verifique relatorio_sensibilidade.md")


if __name__ == "__main__":
    main()
