# ADR 0002: Desconsideração de Restrições Físicas de Estações (MOVE/BRT)

## Status
Aceito

## Contexto
O transporte coletivo de Belo Horizonte possui um sistema BRT (MOVE) onde estações operam em nível, exigindo ônibus com portas altas à esquerda (como Articulados e veículos Padron modificados). O escopo do TCC utiliza a capacidade do veículo como variável de decisão, delegando ao algoritmo NSGA-II a tarefa de selecionar qual modelo de veículo (Micro, Convencional, Padron ou Articulado) deve assumir determinada viagem no horário de pico ou de vale. 

## Decisão
Decidiu-se ignorar quaisquer restrições físicas relacionadas à compatibilidade das plataformas de embarque/desembarque. Assume-se para a simulação que todo e qualquer veículo de qualquer categoria pode operar livremente em qualquer linha e efetuar paradas em qualquer estação ou ponto, incluindo os corredores MOVE.

## Consequências
- A formulação foca puramente no aspecto da capacidade vs. demanda, e custo vs. desconforto, tornando o problema um cenário puramente matemático.
- O algoritmo genético terá total liberdade estrutural, podendo sugerir frotas de micro-ônibus atuando em linhas pesadas e troncais no horário de vale.
- Soluções encontradas pelo algoritmo podem ser inviáveis na aplicação prática direta sem adaptação da infraestrutura física da cidade.
