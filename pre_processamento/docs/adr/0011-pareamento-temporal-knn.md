# 0011 - Pareamento Temporal via K-Nearest Neighbors (KNN)

## Status
Obsoleto (Substituído pelo ADR 0016)
## Contexto
O algoritmo genético (NSGA-II) requer a lotação por trecho de viagens reais do sistema para otimizar o tamanho dos veículos. O Quadro de Horários oficial com as viagens despachadas está na Matriz Consolidada Operacional (MCO). No entanto, os perfis de subida e descida de passageiros são extraídos de bases de pesquisa históricas ("Sobe e Desce") que são amostrais e raramente ocorrem no exato mesmo minuto dos despachos atuais do MCO.

## Decisão
Foi decidido utilizar um algoritmo K-Nearest Neighbors (KNN) via `pandas.merge_asof` com uma tolerância máxima de 60 minutos. O sistema busca parear cada viagem despachada no MCO com o comportamento de embarque/desembarque mais próximo no tempo registrado na base amostral, mantendo compatibilidade de Linha, Sentido e Tipo de Dia.

## Consequências
- **Positivas:** Permite associar o quadro real (fixo para o MVT-VSP) a taxas de renovação de passageiros coerentes com o horário do dia, capturando as dinâmicas de pico da manhã e pico da tarde.
- **Negativas:** Nos casos em que a amostragem histórica é muito esparsa, a restrição de 60 minutos pode não encontrar vizinhos próximos, gerando viagens "órfãs" de dados (vide ADR 0012).
