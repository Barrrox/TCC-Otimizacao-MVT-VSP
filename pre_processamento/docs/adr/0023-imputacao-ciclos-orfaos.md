# ADR 0023: Imputação de Ciclos Órfãos por Fallback de Vizinhança

## Status
Aceito

## Contexto
Conforme documentado no [ADR 0020](0020-nearest-match-ciclo-id-embarques.md), o pipeline utiliza uma estratégia de *nearest-match temporal* para associar viagens reais (Matriz Consolidada Operacional - MCO) ao Quadro de Horários planejado (`Ciclo_ID`). 

Durante a execução da linha `3030_01`, foi observado o fenômeno de **Ciclos Órfãos**. Em cenários onde há adiantamentos ou atrasos sistemáticos na operação, as viagens reais são "puxadas" pela matemática do *nearest-match* para os ciclos cronologicamente adjacentes. Por exemplo, viagens operadas próximas das 04:51 (Ciclo 5) ocorreram às 04:40 e 05:00, associando-se respectivamente aos Ciclos 4 (04:31) e 6 (05:03). 

Como consequência, o Ciclo 5 (assim como outros identificados: 2, 15, 25 e 80) não foi considerado "o mais próximo" de nenhuma viagem histórica e recebeu **zero associações**. Durante a montagem final, esses ciclos ficaram com `0.0` embarques em todos os Pontos de Embarque e Desembarque (PEDs). Caso essa matriz seguisse para o NSGA-II sem tratamento, o algoritmo genético minimizaria o custo alocando o menor veículo possível (ex: Miniônibus) para essas viagens específicas, acreditando se tratar de uma viagem fantasma/vazia.

## Decisão
Implementou-se no script `montar_estrutura_entrada.py` um mecanismo de **Imputação de Vizinhança (Fallback)** executado ao final da montagem da hierarquia de dados, antes da serialização para `.pkl`.

A regra estabelecida é:
1. Ao final da montagem, o script varre todos os ciclos da linha.
2. Se um ciclo terminar com demanda perfeitamente igual a zero (soma de embarques de todos os PEDs == `0.0`), ele é classificado como "órfão".
3. O script busca o ciclo *válido* (com demanda > 0) que possui a **menor diferença absoluta** em minutos na hora de saída.
4. **Copia-se integralmente a curva de embarques (PED a PED)** do ciclo vizinho para o ciclo órfão.

## Justificativa
* A estratégia de cópia (fallback) garante que a viagem programada terá um volume de passageiros realista para o seu respectivo horário do dia.
* Previne que o otimizador NSGA-II (que lida com o tamanho do ônibus como variável de decisão) explore soluções irrealistas e triviais (ônibus menor = menor custo, já que desconforto seria igual a zero na viagem sem passageiros).
* Os passageiros daquela faixa horária originalmente não foram perdidos pelo pré-processamento, apenas foram super-alocados densamente nos ciclos vizinhos devido à matemática do *nearest-match*. Ao copiar a curva do vizinho, restauramos a representatividade da demanda naquela viagem isolada.
* Intervenção "feijão com arroz", simples e contida num único ponto arquitetural (final da montagem), mantendo as regras de processamento bruto e matching idênticas.

## Consequências
* O log de advertência que alertava sobre "ciclos sem embarques históricos" terá seu efeito mitigado para a modelagem.
* Em painéis de visualização do dashboard (Macro-Fluxo), poderá ser observada uma repetição idêntica de lote entre dois ciclos vizinhos. Esse achatamento/espelhamento local é aceitável, pois simula com razoabilidade uma viagem imediatamente seguinte numa faixa de pico ou vale.
