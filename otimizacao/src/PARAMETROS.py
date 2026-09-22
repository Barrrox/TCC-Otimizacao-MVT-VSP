import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT_DIR = os.path.dirname(BASE_DIR)
caminho_pkl = os.path.join(ROOT_DIR, "pre_processamento", "data", "03_processed", "estrutura_nsga2.pkl")

LINHAS = ['4802A_05', '638_01', '3030_01', '8350_02']
PENALIDADE_SOBRA = 3.5

# Hiperparâmetros do NSGA-II
POP_SIZE = 200
N_GEN = 100
