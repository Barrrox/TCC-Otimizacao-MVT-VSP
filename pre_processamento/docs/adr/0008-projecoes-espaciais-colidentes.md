# 0008 - Tratamento de Projeções Espaciais Colidentes

## Contexto
Mesmo após a resolução de coordenadas idênticas (ADR 0007), identificamos trechos com distâncias nulas (0.0m) entre pontos fisicamente distantes (ex: linha `8350_02`, com ~400 metros de diferença).
Isso ocorre porque o traçado oficial em linha (`LineString`) fornecido pelo órgão gestor é ocasionalmente menor que o trajeto físico dos ônibus. 
Quando PEDs que estão "atrás" do ponto inicial do traçado são projetados para a linha oficial, o projetor geométrico (`Shapely`) faz com que todos eles escorreguem e colidam no ponto exato de início da geometria (`Distancia_Acumulada = 0.0`). Isso gerava trechos onde a distância acumulada não avançava, resultando em delta = 0.

## Decisão
Foi decidido **agrupar PEDs que colidem na mesma projeção espacial (`Distancia_Acumulada`)**.
1. Após projetar todos os PEDs na linha oficial, qualquer duplicata no valor de distância acumulada será removida da topologia do grafo, mantendo-se apenas o último nó projetado naquele ponto.
2. Assim como no ADR 0007, a demanda desses pontos será agregada ao nó sobrevivente através do arquivo de mapeamento "De/Para".

## Consequências
- **Positivas:** Garante que toda aresta válida no grafo de roteamento possua uma distância estritamente positiva (`> 0`). Previne inconsistências matemáticas onde ônibus supostamente viajariam trechos sem gastar combustível/tempo. A massa de passageiros é preservada.
- **Negativas:** Pode haver pequenos deslocamentos lógicos de onde os passageiros subiram. Na prática, como a colisão geralmente ocorre nos pontos terminais (início/fim), os passageiros são logicamente empurrados para o "portão" mais próximo da rota oficial, o que é plenamente aceitável para o propósito macroscópico da simulação NSGA-II.
