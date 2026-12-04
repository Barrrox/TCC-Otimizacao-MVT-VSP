# Relatório Consolidado de Sensibilidade

- Penalidade base: 3.5; fatores: [1, 2, 3]
- O f2 bruto inclui penalidade. Para comparabilidade, os gráficos de Pareto (`sensibilidade_pareto_*.png`) reavaliam a solução sob a mesma penalidade base.

## Linha 3030_01
- Crescimento monotônico de capacidade? **NÃO**
- Crescimento monotônico de custo mínimo? **NÃO**

| Fator | Gerações | Soluções na frente | Mini % | Conv. % | Padron % | Artic. % | Cap. média | min f1 (R$) |
|---|---|---|---|---|---|---|---|---|
| 1x | 250 | 94 | 48.7 | 42.6 | 1.9 | 6.8 | 56.99 | 6136.02 |
| 2x | 250 | 93 | 50.4 | 41.4 | 1.9 | 6.3 | 56.21 | 5988.80 |
| 3x | 250 | 98 | 55.6 | 37.7 | 1.7 | 5.0 | 53.87 | 5890.66 |

## Conclusão / Hipótese Direcional
A análise revela se há tendência da meta-heurística em favorecer ônibus maiores quando a punição aumenta.
*(Se NÃO houver monotonicidade na maioria das rotas, o modelo é fracamente sensível ao parâmetro neste range.)*