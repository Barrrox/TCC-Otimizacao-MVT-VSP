from PARAMETROS import *
import sys
import pickle
sys.path.append("../../")

from shared.classes import LinhaData



def main():

    # load dados

    dados = pickle.load(caminho_pkl)

    # # Para cada linha, chama nsga
    # for linha in LINHAS:

    nsga(dados['dias']['util'][linha],
                      dados['parametros_frota'])

