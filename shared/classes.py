from dataclasses import dataclass, field

@dataclass
class PEDData:
    """
    Dados de um Ponto de Embarque/Desembarque (PED) em um ciclo específico.

    Nota sobre 'sequencia_ped': é o ID topológico (PED_Origem no CSV de distâncias),
    podendo ter saltos não-sequenciais (ex: 1, 2, 3, 4, 9, 6). Não é posicional.
    """
    sequencia_ped: int        # ID topológico do PED (PED_Origem no CSV)
    embarques: float          # passageiros estimados (média histórica do dia típico)
    taxa_desembarque: float   # fração [0.0, 1.0] de passageiros que desembarcam
    distancia_prox_m: float   # distância até o próximo PED (m); 0.0 no terminal
    tempo_prox_seg: float     # tempo até o próximo PED (seg, dia útil); 0.0 no terminal


@dataclass
class CicloData:
    """
    Dados de um ciclo (Ida [+Volta]) do dia típico.

    'ciclo_id' é 1-indexed e alinha-se com a coluna Ciclo_ID do headways.csv.
    'tabela_mestre' = [PEDs_Ida]              para circulares (638_01, 3030_01);
                      [PEDs_Ida]+[PEDs_Volta] para lineares   (4802A_05, 8350_02).
    """
    ciclo_id: int                           # 1-indexed, alinhado com headways.csv
    hora_saida_min: float                   # Saida_PC1_Min (min desde meia-noite)
    faixa_horaria_key: str                  # truncado ao múltiplo de 10 ('HH:MM')
    headway_seg: float                      # headway em segundos até o próximo ciclo
    tabela_mestre: list[PEDData] = field(default_factory=list)


@dataclass
class LinhaData:
    """
    Dados de uma linha de ônibus para um tipo de dia.

    'dist_total_linha_m' = soma trechos Ida [+ Volta] — constante para todos os ciclos.
    'custo_por_tipo' = CV_km[tipo] × dist_total_linha_m / 1000  (R$/ciclo por tipo).
    """
    linha: str                              # ex: '638_01'
    rota_tipo: str                          # 'circular' | 'linear'
    dist_total_linha_m: float               # metros
    custo_por_tipo: dict[int, float]        # {0: R$, 1: R$, ...}
    ciclos: list[CicloData] = field(default_factory=list)  # ordenado por Ciclo_ID
