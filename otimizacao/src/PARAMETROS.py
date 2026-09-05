import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
caminho_pkl = os.path.join(BASE_DIR, "entrada", "estrutura_nsga2.pkl")

LINHAS = ['4802A_05', '638_01', '3030_01', '8350_02']
PENALIDADE_SOBRA = 3.5

# Hiperparâmetros do NSGA-II
POP_SIZE = 300
N_GEN = 50
