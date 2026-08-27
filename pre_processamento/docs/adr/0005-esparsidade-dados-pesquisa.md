# ADR 0005: Esparsidade e Singularidade Temporal dos Dados de Pesquisa (Embarque/Desembarque)

## Status
Resolvido Definitivamente (via ADRs 0015, 0016 e 0019)

## Contexto
Durante a implementação do agrupamento granular de taxas de desembarque por `Hora Viagem` (para as linhas selecionadas no ADR 0001), identificou-se que a base de dados bruta da SUMOB ("Sobe/Desce" - Pesquisa de Embarque e Desembarque) possui uma esparsidade temporal severa. Ao inspecionar os dados de horários específicos (ex: viagem das 07:59 da linha 4802A_05), verificou-se que esses horários contam com observações referentes a **um único dia do ano** (ex: um único dia útil, um único sábado, um único domingo observados). 

Isso significa que a "taxa de desembarque" granular por horário de viagem não representa uma média estatística ao longo de vários dias (meses) para aquele horário específico. Em vez disso, ela é muitas vezes uma "fotografia" de uma única viagem realizada em uma data pontual. Consequentemente, anomalias daquele dia específico, bem como variações operacionais (como ausência de dados em determinados PEDs ou desvios de rota temporários), são refletidas diretamente nas taxas, gerando ruído e buracos na matriz de transição de passageiros ao longo da sequência de pontos.

## Decisão
O impacto da singularidade temporal nos dados exige alinhamento com a banca avaliadora do TCC quanto à viabilidade do uso das taxas de desembarque na simulação do NSGA-II. Foram levantadas as seguintes opções para deliberação:

1. **Utilizar os dados como estão (Limitação declarada):** Manter a granularidade por `Hora Viagem` aceitando os dados de um único dia como amostra representativa do comportamento espacial daquele horário. A esparsidade da base pública deve ser documentada explicitamente como limitação da pesquisa no texto do TCC.
2. **Reversão para a média diária:** Calcular a taxa de desembarque apenas por PED e Tipo de Dia (ignorando o horário de saída). Isso torna a matriz mais consistente e livre de buracos operacionais pontuais, porém sacrifica a variação crítica de lotação entre horários de pico e vale.
3. **Agrupamento por Faixas Horárias (Clustering):** Agrupar as viagens por períodos do dia (ex: Pico Manhã 06:00-08:59, Vale, Pico Tarde). Isso agrega mais amostras (viagens adjacentes) para compor a taxa, diluindo erros e mantendo certa fidelidade temporal, sendo um meio-termo matemático viável.

## Consequências
- A diretriz adotada acabou sendo a **Opção 3** (agrupamento por faixas temporais estendidas), implementada e formalizada oficialmente através do **ADR 0019 (Janela Deslizante)**, que calcula a taxa em bins de 10 minutos utilizando uma amostra móvel de 1 hora.
- O script `src/taxas_desembarque.py` foi devidamente refatorado para esta nova lógica.
