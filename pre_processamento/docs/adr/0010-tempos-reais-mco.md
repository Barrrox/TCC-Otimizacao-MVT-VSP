# 0010 - Utilização de Tempos Reais Médios via MCO para Dinâmica de Viagem

## Contexto
O simulador do NSGA-II necessita do tempo de percurso entre cada par de pontos (arestas do grafo) para simular as viagens de ônibus, calcular o tempo de ciclo, determinar os intervalos operacionais (headways) e dimensionar o tamanho da frota exigida. 
Os quadros e tabelas de horário do órgão gestor informam o tempo *planejado*, que frequentemente não reflete as condições reais enfrentadas nas ruas (trânsito, horários de pico, anomalias de fim de semana).

## Decisão
Foi decidido **utilizar a Matriz Consolidada Operacional (MCO) para extrair os tempos médios reais de viagem**, descartando o tempo estático das tabelas de planejamento.
1. O script filtra a MCO para reter apenas as viagens produtivas e sem ocorrências de desvio (`TOTAL USUARIOS > 0` e `OCORRENCIA` vazia).
2. Calcula-se a diferença `CHEGADA - SAIDA` (tratando viradas de dia).
3. A média dos tempos totais é extraída agrupando por **Sentido (Ida/Volta)** e **Tipo de Dia (Útil, Sábado, Domingo)**.
4. O tempo total médio é rateado entre cada trecho do percurso baseando-se na distância física:
   `Tempo_Trecho = (Distancia_Trecho / Distancia_Total) * Tempo_Medio_Rota`

## Consequências
- **Positivas:** A alocação da frota pelo algoritmo de otimização será calcada na realidade das vias, prevenindo que ônibus teóricos andem "mais rápido" que a física permite na simulação. Distingue perfeitamente o impacto do tráfego nos fins de semana em relação aos dias úteis.
- **Negativas:** Assumimos uma velocidade média homogênea por toda a extensão da linha (o tempo é diluído apenas pela distância física do trecho). Nuances locais de trânsito em quarteirões específicos são ignoradas, o que é um trade-off perfeitamente aceitável para o escopo macroscópico e tático deste projeto.
