import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT_DIR = os.path.dirname(BASE_DIR)
caminho_pkl = os.path.join(ROOT_DIR, "pre_processamento", "data", "03_processed", "estrutura_nsga2.pkl")

LINHAS = ['4802A_05', '638_01', '3030_01', '8350_02']
PENALIDADE_SOBRA = 3.5

# Hiperparâmetros do NSGA-II
POP_SIZE = 200
N_GEN = 500       # Teto de geracoes (o early stop encerra antes quando converge)

# Critérios de Parada (Early Stop)
FTOL = 0.0025       # Tolerância de convergência nos objetivos (0.25% de melhoria)
PERIOD = 15         # Janela de paciência para declarar convergência

# Execucoes independentes (multi-seed). Seed 1 = run de referencia da monografia.
SEEDS = list(range(1, 11))
SEED_REFERENCIA = 1
