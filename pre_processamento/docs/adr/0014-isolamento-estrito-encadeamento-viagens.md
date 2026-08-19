# 0014 - Isolamento Estrito do Encadeamento Físico de Viagens

## Contexto
Para calcular as taxas de desembarque históricas a partir do saldo pontual em viagens amostrais, o script utilizava a função `shift(1)` baseada apenas no agrupamento por `Hora Viagem`. Isso gerava um vazamento matemático severo: saldos de viagens feitas em dias diferentes (ou sentidos diferentes) no mesmo horário se mesclavam, injetando passageiros de uma viagem em outra na linha de processamento.

## Decisão
A propagação do Saldo de Passageiros (encadeamento do veículo) deve ocorrer estritamente sob agrupamentos com a máxima granularidade de isolamento: `[Data Pesquisa, Rota, Hora Viagem]`.

## Consequências
- **Positivas:** Garante isolamento físico perfeito da amostragem. O saldo herdado por um ponto anterior pertence 100% à mesma viagem de ônibus realizada naquele mesmo dia e naquela direção específica, higienizando os cálculos de taxa média.
- **Negativas:** Maior custo computacional no agrupamento (pandas `groupby`) devido à explosão combinatória das três chaves, plenamente aceitável dado o escopo do projeto.
