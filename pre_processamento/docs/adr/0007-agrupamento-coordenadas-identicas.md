# 0007 - Agrupamento de PEDs com Coordenadas Idênticas

## Contexto
Durante o cálculo de distâncias entre os pontos de parada (PEDs) usando projeção espacial (`Shapely`), identificamos a ocorrência de distâncias zeradas (0.0m) entre PEDs consecutivos (ex: linha `4802A_05`).
Analisando a base de entrada (Sobe e Desce), notou-se que esses PEDs apresentavam exatamente a mesma coordenada geográfica (Latitude e Longitude), possivelmente devido a cadastros duplicados ou erros de digitação do órgão gestor.
Ao tentar projetar duas coordenadas idênticas na geometria da rota, o resultado da distância entre elas é invariavelmente nulo.

## Decisão
Foi decidido **agrupar PEDs que possuem coordenadas idênticas** dentro do mesmo sentido da rota (`Rota`, `Latitude`, `Longitude`).
1. O algoritmo manterá apenas o primeiro PED encontrado fisicamente para atuar como nó daquele espaço geográfico na matriz de distâncias.
2. Para respeitar a lei de conservação de demanda, os passageiros (embarques e desembarques) dos PEDs duplicados/removidos serão **somados** ao PED mantido durante a etapa de `taxas_desembarque.py`, utilizando um dicionário de mapeamento "De/Para".

## Consequências
- **Positivas:** Elimina arestas com 0 metros na topologia do NSGA-II, simplificando as restrições matemáticas e estabilizando o algoritmo. Impede perda de passageiros pela agregação de demanda.
- **Negativas:** Requer um controle rigoroso no mapeamento de PEDs ("De/Para") que deve transitar entre os scripts de distância e de taxas de desembarque.
