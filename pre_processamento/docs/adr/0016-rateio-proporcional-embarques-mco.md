# ADR 0016: Rateio Proporcional de Embarques via TOTAL USUARIOS do MCO

## Status
Aceito

## Contexto
Pipeline precisava distribuir os embarques estimados da Prefeitura (granularidade: hora fechada por PED) entre as viagens reais do MCO (granularidade: corrida individual com horário exato). Duas abordagens anteriores foram descartadas:

- **KNN (ADR 0011):** Dependia da base Sobe/Desce de 2018 (esparsa). Gerava viagens "órfãs" sem dados, especialmente nos finais de semana (razão do ADR 0015).
- **Divisão Uniforme (1/N):** Distribuir igualmente entre N viagens da hora ignora a variação real de demanda entre corridas.

## Decisão
Usar o campo `TOTAL USUARIOS` do MCO como peso proporcional para rateio dos embarques estimados da Prefeitura dentro de cada bloco (hora, sentido).

**Fórmula:**
```
peso_i = (TOTAL_USUARIOS_i / Σ(TOTAL_USUARIOS em mesma hora e sentido)) * n_dias
embarques_viagem_i_PED_x = estimativa[hora][PED_x] * peso_i
```
*(Onde `n_dias` é a quantidade de dias distintos presentes na base MCO. A multiplicação é obrigatória porque a base MCO contempla um mês inteiro de operação, enquanto a base de estimativas da Prefeitura representa um único dia típico. O `n_dias` normaliza a escala matemática).*

**Taxa de Desembarque:** média histórica do Sobe/Desce agrupada por (hora, Rota, PED). Fallback: média diária do PED.

**Reset de Carga:** `carga_atual = 0` no início de cada viagem. Terminal esvazia o ônibus (passageiros não permanecem entre viagens — ver restrição geográfica do TCC).

## Justificativa Estatística
`TOTAL USUARIOS` captura o volume real de catracadas de cada corrida. Viagem com mais catracadas de fato atraiu mais passageiros ao longo dos pontos. É proxy mais informativo que divisão uniforme e não requer dados de 2018 (elimina problema de esparsidade do KNN).

## Suposição Simplificadora (Limitação)
A proporção de embarques por PED é assumida constante dentro da viagem proporcional ao volume total da corrida. Variações intra-hora na distribuição espacial são ignoradas. Esta limitação deve ser documentada como simplificação metodológica no texto do TCC.

## Consequências
- **Positivas:** Elimina dependência da base Sobe/Desce para embarques. Usa dados reais de 2025 (MCO). Cobre 100% das viagens sem órfãos. Granularidade por viagem individual com escala matemática de passageiros fisicamente coerente (cargas máximas saltando de anomalias fracionárias para 80-100+ usuários no pico).
- **Negativas:** `TOTAL USUARIOS` agrega o trajeto inteiro (PC1 a PC2). Viagens com mais passageiros no retorno ganham peso maior mesmo para PEDs do início da rota. Limitação declarada.
