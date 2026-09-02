import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
caminho_pkl = os.path.join(BASE_DIR, "entrada", "estrutura_nsga2.pkl")

LINHAS = ['638_01', ]
PENALIDADE_SOBRA = 3.5
