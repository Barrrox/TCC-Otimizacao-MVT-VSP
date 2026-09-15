# ADR 0002: Inferência do Cromossomo Base Real por Moda Estatística

## Status
Aceito

## Contexto
O algoritmo NSGA-II otimiza o tipo de veículo alocado para cada viagem (ciclo) ao longo do dia em quatro linhas específicas de Belo Horizonte. Para avaliar a eficácia das Frentes de Pareto geradas pelo modelo (Custo vs. Desconforto), é estritamente necessário compará-las com a **situação real de operação** (baseline empírico).

Originalmente, o relatório utilizava um proxy estático (assumindo frota 100% "Convencional" para todos os ciclos). O desafio de extrair a alocação empírica real (Cromossomo Base) do Movimento de Catraca (MCO) reside na flutuação natural do trânsito:
- A coluna `VIAGEM` do MCO representa a **Data** da operação, não um identificador fixo de quadro de horários.
- Os horários de `SAIDA` variam de dia para dia (ex: um ônibus sai às 07:38 na segunda, e às 07:41 na terça). Tentar cruzar dados inter-dias usando *timestamp* exato falharia.
- Precisamos de uma correspondência 1 para 1 entre a operação real e as variáveis de decisão (índice do ciclo) usadas no algoritmo matemático.

## Decisão
Decidimos inferir o cromossomo base real utilizando uma abordagem de **sequenciamento cronológico seguido por extração de moda estatística**, de acordo com a mesma lógica já homologada em `calcular_headways.py`. 

A mecânica de inferência opera da seguinte forma:
1. **Sequenciamento (`Ciclo_ID`):** Para cada dia útil de operação extraído do MCO (`util.csv`), as viagens válidas são ordenadas cronologicamente pelo horário de `SAIDA` do Ponto de Controle de origem (PC=1). Cada viagem recebe um índice sequencial (`Ciclo_ID` = 1, 2, 3...). 
2. **Mapeamento Inteiro:** O ID numérico do veículo operante é cruzado com a base de frota (`cadastro_frota_abril_2025.xlsx`) para obtenção do seu Padrão ABNT (ex: "CONVENCIONAL") e mapeado para a tipagem inteira do NSGA-II (0=Mini, 1=Convencional, 2=Padron, 3=Articulado).
3. **Agregação em Matriz (Moda):** Constrói-se uma matriz onde as linhas são o `Ciclo_ID` e as colunas as datas de operação. O cromossomo consolidado é obtido calculando a **moda** (o tipo de veículo mais frequente) de cada `Ciclo_ID` ao longo de todos os dias úteis observados. Em caso de empate, o algoritmo utiliza o menor valor inteiro (comportamento determinístico padrão do SciPy).

O processamento é feito off-line (no pré-processamento via `gerar_cromossomo_base.py`), gerando o arquivo estático `cromossomo_base.json`, o qual é lido em tempo de execução pela engine de otimização (`baseline.py`), substituindo o proxy hardcoded.

## Consequências

**Positivas:**
- **Imunidade a Atrasos:** Resolve o problema das pequenas oscilações de horário entre os dias; a viagem nº 5 de segunda-feira é emparelhada com a viagem nº 5 de terça-feira independentemente do minuto exato de saída.
- **Isomorfismo Estrutural:** O cromossomo empírico resultante bate perfeitamente 1:1 com o vetor de tamanho `n_ciclos` gerado dentro da estrutura do `.pkl` (calculada usando a exata mesma mecânica cronológica).
- **Consistência Estatística:** Ao usar a moda em vez de escolher um dia aleatório, mitigamos exceções e quebras de frota, refletindo a intenção operacional majoritária para aquele horário específico.
- **Desacoplamento:** A lógica pesada de cruzamento de frota e extração de modas fica em script de pré-processamento, mantendo o pipeline de otimização leve (cache simples em JSON).

**Negativas/Riscos:**
- **Falhas no Cadastro:** Se um veículo que rodou na linha não estiver listado na planilha oficial de frota (cadastro desatualizado), ou pertencer a um padrão excluído (ex: BRT Misto 86), o modelo aplica silenciosamente o `FALLBACK_TIPO` (Convencional=1) para não quebrar a execução. Adicionou-se log de alerta preventivo para mensurar o % de fallback.
- **Omissão de Viagem:** Se em algum dia específico uma viagem foi suprimida ("buraco" na operação), o sequenciamento empurra a próxima viagem para aquele `Ciclo_ID`. Como usamos a moda agregada de ~22 dias úteis por ciclo, esse ruído local é estatisticamente filtrado.
