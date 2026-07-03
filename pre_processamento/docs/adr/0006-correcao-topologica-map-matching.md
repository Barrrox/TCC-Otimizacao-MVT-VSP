# 6. Correção Topológica e Map Matching de Pontos de Parada

Date: 2026-07-02

## Status

Aceito

## Contexto

Para o desenvolvimento da simulação e uso no algoritmo NSGA-II, é vital calcular as distâncias reais (asfalto) entre os Pontos de Embarque e Desembarque (PEDs), de forma a ratear os tempos de viagem. 
- Distâncias euclidianas (linha reta/Haversine) foram sumariamente descartadas por subestimarem curvas e ignorarem retornos. 
- A abordagem adotada foi o uso de **Map Matching (Snapping)** das coordenadas GPS dos pontos sobre a geometria oficial do ônibus (arquivo `Itinerario`, formato WKT LineString).

No entanto, o processo ingênuo de projetar o ponto no trecho mais próximo da linha apresentou falhas críticas:
1. **Ambiguidade em Rotas Circulares / Sobrepostas:** Ônibus que passam pela mesma rua na ida e na volta atraíam matematicamente os pontos (snapping errôneo para o lado oposto da via).
2. **Sequência Corrompida (Erro da Tabela SUMOB):** As listas oficiais de pesquisa possuíam PEDs fora de ordem (a coluna `Sequencia do PED` relatava pontos em posições que contrariavam a ordem física do asfalto). Ao tentar impor um avanço sequencial (monotonicidade), o algoritmo colapsava gerando distâncias de `0.0` metros e quebrando a conectividade do grafo da rota.

## Decisão

Foi arquitetado e implementado um **Algoritmo de Map Matching com Janela Móvel e Reordenação Espacial**, com as seguintes decisões técnicas:

1. **Abandono do Snap Global por Janela Móvel:** Ao invés de procurar a projeção do GPS no barbante inteiro, limitamos a busca usando `shapely.ops.substring` com um horizonte de 3km à frente e 2km atrás em relação ao ponto anterior. A "cegueira" proposital do script em relação ao resto da rota impede que o ponto dê snap na viagem de volta.
2. **Reordenação Topológica (Override do Dado Oficial):** Decidimos que **a geometria do asfalto tem primazia sobre a tabela humana**. Extraímos a distância acumulada (metros desde o km 0) de cada GPS e aplicamos uma ordenação (`sort`) estritamente pela distância projetada. A ordem original da prefeitura foi descartada, e uma nova sequência foi construída baseada inteiramente no mundo físico. 

## Consequências

- **Positivas:**
  - Garantia matemática de que não haverá saltos quilométricos na rede gerada (outliers).
  - Remoção absoluta de distâncias iguais a `0.0m`, proporcionando uma modelagem de rede contínua e saudável (grafos com pesos positivos) fundamental para as metas do TCC e do NSGA-II.
  - O script consegue lidar com buracos e desordens da tabela da SUMOB de forma autônoma.
- **Negativas/Limitações:**
  - O pipeline altera a `Sequência do PED` reportada. As novas numerações e sequências da camada processada **não baterão 1 para 1** com relatórios brutos da SUMOB. Caso seja necessário realizar junções (`MERGE`/`JOIN`) com novas planilhas no futuro, será mandatório usar *chaves espaciais* (Lat/Lon) ou de *endereço*, e nunca a chave sequencial.
