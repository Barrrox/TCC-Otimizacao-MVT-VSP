# ADR 0020: Nearest-Match Temporal para Atribuição de Ciclo_ID nos Embarques Rateados

## Status
Aceito

## Contexto
O arquivo `headways/{linha}.csv` registra o **dia típico** de cada linha: cada linha da tabela
é um `Ciclo_ID` (1-indexed) com seu horário médio de saída do PC1 (`Saida_PC1_Min`, em minutos
decimais desde meia-noite) e o headway associado. Esses valores são médias calculadas sobre o
histórico da MCO.

O arquivo `embarques_rateados/{linha}/util.csv`, por sua vez, contém dados de dias reais
individuais: cada linha é uma observação (viagem × PED) com `SAIDA` como datetime completo
(ex: `2025-09-01 04:20:00`). Por conter múltiplos dias de operação, uma mesma "hora de saída"
do dia típico aparece como vários datetimes levemente distintos (ex: `04:20`, `04:21`, `04:22`
em dias diferentes) — gerando 304 HH:MM únicos para uma linha com apenas 46 ciclos no dia típico.

Não existe coluna `Ciclo_ID` nos embarques rateados; o join precisa ser inferido por proximidade
temporal.

## Decisão
O script `montar_estrutura_entrada.py` atribui `Ciclo_ID` a cada viagem dos embarques via
**nearest-match vetorizado**: para cada viagem, calcula-se a diferença absoluta entre
`saida_min` e `Saida_PC1_Min` (ou `Saida_PC2_Min` para viagens de Volta em linhas lineares),
atribuindo o `Ciclo_ID` do headway com menor diferença.

**Tolerância adotada: ±20 minutos.**
Viagens cuja menor diferença excede 20 min são descartadas — são viagens extras, reforços ou
variações operacionais atípicas sem equivalente no dia típico.

Após a atribuição, o dia típico é construído por **média de `Embarques_Rateados`** agrupada
por `(Ciclo_ID, SENTIDO, Sequencia_PED)` sobre todos os dias históricos do período.

## Justificativa da Tolerância (±20 min)

- O menor headway observado no conjunto de dados é ~10 min (linhas densas como 3030_01 no pico).
  Uma tolerância de 20 min é inferior ao headway mínimo, garantindo que não haja ambiguidade
  de atribuição (cada viagem só pode ser associada a exatamente um `Ciclo_ID`).
- O maior headway observado é ~156 min (8350_02, ciclo 1 — madrugada). Nesse regime esparso,
  viagens fora de ±20 min são genuinamente atípicas e não devem contaminar o dia típico.
- Taxa de descarte empiricamente baixa em todas as linhas:

| Linha | Descartadas | Total | Taxa |
|---|---|---|---|
| `4802A_05` | 9.432 | 162.669 | 5,8% |
| `638_01` | 0 | 31.062 | 0,0% |
| `3030_01` | 590 | 104.312 | 0,6% |
| `8350_02` | 3.172 | 129.900 | 2,4% |

## Consequências
- **Ciclos sem cobertura histórica** (embarques = 0,0 para todos os PEDs) surgem naturalmente
  para ciclos de madrugada ou pontuais com poucas observações no período histórico. Esses ciclos
  são mantidos na estrutura com embarques zerados — o avaliador NSGA-II os trata como viagens
  com demanda zero (penalidade apenas de custo, sem desconforto).
- A tolerância é parametrizada como constante `TOLERANCIA_MATCH_MIN` em
  `montar_estrutura_entrada.py` e pode ser ajustada em experimentos futuros sem impacto
  nos dados intermediários.
- Para linhas lineares (`4802A_05`, `8350_02`): viagens de `SENTIDO=Volta` são matched contra
  `Saida_PC2_Min` (hora de saída do PC2), não contra `Saida_PC1_Min`.
